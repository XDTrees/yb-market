# -*- coding: utf-8 -*-
"""Q 版骨骼点标注工具

从一张正面 A-Pose 的 Q 版图，自动估算 16 个关节点的归一化坐标，
输出 skeleton.json，并渲染一张带标记的示意图供人工核对。

用法：
    python rig_annotate.py <图片> [--out-dir <目录>]
    python rig_annotate.py --dir <目录>

原理（不依赖深度学习）：
  1. 抠出主体（纯白底 → alpha）
  2. 求主体 bbox，按人体比例把身高分成头/躯干/腿三段
  3. 在肩、肘、腕、髋、膝的高度上，用「横向扫描线的分段」找左右肢体中心
  4. 归一化后按 CHIBI-SPEC.md 第 4.0 节的骨骼名写出
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

# 各关节在「身高方向」的默认比例（相对于主体 bbox 高度）
# 值来自 CHIBI-SPEC.md 4.0 表的模板，实际会再按扫描结果微调
V_RATIO = {
    "root":        1.00,
    "hip":         0.62,
    "spine":       0.55,
    "chest":       0.45,
    "neck":        0.36,
    "head":        0.30,
    "shoulder_l":  0.40,
    "arm_l_upper": 0.46,
    "arm_l_lower": 0.58,
    "shoulder_r":  0.40,
    "arm_r_upper": 0.46,
    "arm_r_lower": 0.58,
    "leg_l_upper": 0.66,
    "leg_l_lower": 0.84,
    "leg_r_upper": 0.66,
    "leg_r_lower": 0.84,
}

# 父级关系
PARENT = {
    "hip": "root",
    "spine": "hip",
    "chest": "spine",
    "neck": "chest",
    "head": "neck",
    "shoulder_l": "chest",
    "arm_l_upper": "shoulder_l",
    "arm_l_lower": "arm_l_upper",
    "shoulder_r": "chest",
    "arm_r_upper": "shoulder_r",
    "arm_r_lower": "arm_r_upper",
    "leg_l_upper": "hip",
    "leg_l_lower": "leg_l_upper",
    "leg_r_upper": "hip",
    "leg_r_lower": "leg_r_upper",
}


def subject_mask(im: Image.Image, tol=246):
    """求主体掩码（True=主体）。

    优先用 alpha 通道（透明 PNG）；没有 alpha 时退回「非白像素」判断。
    """
    if im.mode == "RGBA" or "A" in im.getbands():
        a = im.getchannel("A")
        w, h = a.size
        ap = a.load()
        mask = bytearray(w * h)
        for y in range(h):
            row = y * w
            for x in range(w):
                if ap[x, y] > 40:
                    mask[row + x] = 1
        # alpha 全不透明（等于没有透明信息）时退回白色判断
        if sum(mask) > w * h * 0.98:
            pass
        else:
            return mask, w, h

    rgb = im.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    mask = bytearray(w * h)
    for y in range(h):
        row = y * w
        for x in range(w):
            r, g, b = px[x, y]
            if r < tol or g < tol or b < tol:
                mask[row + x] = 1
    return mask, w, h


def bbox_of(mask, w, h):
    minx, miny, maxx, maxy = w, h, -1, -1
    for y in range(h):
        row = y * w
        for x in range(w):
            if mask[row + x]:
                if x < minx:
                    minx = x
                if x > maxx:
                    maxx = x
                if y < miny:
                    miny = y
                if y > maxy:
                    maxy = y
    if maxx < 0:
        return None
    return (minx, miny, maxx, maxy)


def segments_at(mask, w, h, y, x0, x1):
    """扫描线分段：返回 [(中心x, 宽度), ...]。"""
    segs = []
    run_start = None
    for x in range(x0, x1 + 1):
        on = bool(mask[y * w + x]) if 0 <= y < h else False
        if on and run_start is None:
            run_start = x
        elif not on and run_start is not None:
            segs.append(((run_start + x - 1) / 2, x - run_start))
            run_start = None
    if run_start is not None:
        segs.append(((run_start + x1) / 2, x1 - run_start + 1))
    return segs


def find_neck_y(mask, w, h, x0, y0, x1, y1) -> float:
    """检测脖子位置（相对主体高度的 0~1）。

    Q 版头大，头肩比例与真人不同，不能套固定比例。
    做法：从上往下扫描行宽，宽度曲线呈「头顶窄 → 脸/发宽（峰）→ 脖子窄（谷）→ 肩宽」，
    取峰之后的第一个显著谷底作为脖子。
    """
    def width_at(y):
        n = 0
        row = y * w
        for x in range(x0, x1 + 1):
            if mask[row + x]:
                n += 1
        return n

    bh = y1 - y0
    samples = []
    for t in range(2, 76):
        y = int(y0 + bh * t / 100)
        y = max(0, min(h - 1, y))
        samples.append((t / 100, width_at(y)))

    if not samples:
        return 0.34

    mw = max(s[1] for s in samples)
    if mw == 0:
        return 0.34

    peak_i = max(range(len(samples)), key=lambda i: samples[i][1])
    # 从峰往后找第一个跌破峰值 62% 的位置，再往后取最小点
    for i in range(peak_i, len(samples)):
        if samples[i][1] < mw * 0.62:
            j = i
            while j + 1 < len(samples) and samples[j + 1][1] <= samples[j][1]:
                j += 1
            return max(0.22, min(0.50, samples[j][0]))
    return 0.34


def estimate(im: Image.Image):
    mask, w, h = subject_mask(im)
    bb = bbox_of(mask, w, h)
    if not bb:
        return None, None
    x0, y0, x1, y1 = bb
    bw, bh = x1 - x0, y1 - y0
    cx_body = (x0 + x1) / 2

    # 先检测脖子，据此重建纵向比例（Q 版头占 30%~45%）
    neck_r = find_neck_y(mask, w, h, x0, y0, x1, y1)

    # 以脖子为锚点重新分配：
    #   head 中心 = 头顶到脖子中点
    #   chest    = 脖子 + 剩余高度的 12%
    #   hip      = 脖子 + 剩余高度的 38%
    #   knee     = 脖子 + 剩余高度的 68%
    #   root     = 脚底
    rest = 1.0 - neck_r
    v = {
        "head":        neck_r * 0.52,
        "neck":        neck_r,
        "shoulder_l":  neck_r + rest * 0.05,
        "shoulder_r":  neck_r + rest * 0.05,
        "chest":       neck_r + rest * 0.13,
        "spine":       neck_r + rest * 0.26,
        "arm_l_upper": neck_r + rest * 0.18,
        "arm_r_upper": neck_r + rest * 0.18,
        "arm_l_lower": neck_r + rest * 0.34,
        "arm_r_lower": neck_r + rest * 0.34,
        "hip":         neck_r + rest * 0.38,
        "leg_l_upper": neck_r + rest * 0.42,
        "leg_r_upper": neck_r + rest * 0.42,
        "leg_l_lower": neck_r + rest * 0.70,
        "leg_r_lower": neck_r + rest * 0.70,
        "root":        1.00,
    }

    pts = {}
    for name, vr in v.items():
        y = int(y0 + bh * vr)
        y = max(0, min(h - 1, y))
        pts[name] = (cx_body, y)

    # 手臂：在肩/肘/腕高度找左右两段（3 段说明四肢分离）
    # 命名遵循 CHIBI-SPEC 4.0：arm_l_upper / arm_r_upper（左右在前，段位在后）
    for side_l, side_r, vr in (
        ("shoulder_l", "shoulder_r", v["shoulder_l"]),
        ("arm_l_upper", "arm_r_upper", v["arm_l_upper"]),
        ("arm_l_lower", "arm_r_lower", v["arm_l_lower"]),
    ):
        y = int(y0 + bh * vr)
        y = max(0, min(h - 1, y))
        segs = segments_at(mask, w, h, y, x0, x1)
        segs = [s for s in segs if s[1] >= bw * 0.04]
        if len(segs) >= 3:
            pts[side_l] = (segs[0][0], y)
            pts[side_r] = (segs[-1][0], y)
        elif len(segs) == 2:
            pts[side_l] = (segs[0][0], y)
            pts[side_r] = (segs[-1][0], y)
        else:
            # 手臂与躯干粘连（袍子/袖子遮住）→ 按体宽比例估算左右位置
            span = {"shoulder_l": 0.34, "arm_l_upper": 0.30,
                    "arm_l_lower": 0.26}[side_l]
            half = bw * span / 2
            pts[side_l] = (cx_body - half, y)
            pts[side_r] = (cx_body + half, y)

    # 腿：在髋/膝高度找两段
    for side_l, side_r, vr in (
        ("leg_l_upper", "leg_r_upper", v["leg_l_upper"]),
        ("leg_l_lower", "leg_r_lower", v["leg_l_lower"]),
    ):
        y = int(y0 + bh * vr)
        y = max(0, min(h - 1, y))
        segs = segments_at(mask, w, h, y, x0, x1)
        segs = [s for s in segs if s[1] >= bw * 0.05]
        if len(segs) >= 2:
            pts[side_l] = (segs[0][0], y)
            pts[side_r] = (segs[-1][0], y)
        else:
            half = bw * 0.11
            pts[side_l] = (cx_body - half, y)
            pts[side_r] = (cx_body + half, y)

    out = {}
    for name, (px_, py_) in pts.items():
        out[name] = (round(px_ / w, 4), round(py_ / h, 4))

    out["root"] = (round(cx_body / w, 4), round(y1 / h, 4))
    return out, (x0, y0, x1, y1)


def draw_annotated(im: Image.Image, pts: dict, out_path: Path):
    """渲染带骨骼标记的示意图。"""
    w, h = im.size
    # 统一铺一层浅色底，透明图也能看清
    base = Image.new("RGB", (w, h), (250, 250, 252))
    if im.mode == "RGBA":
        base.paste(im, (0, 0), im)
    else:
        base.paste(im.convert("RGB"), (0, 0))
    d = ImageDraw.Draw(base)

    # 先画骨骼连线
    for child, parent in PARENT.items():
        if child in pts and parent in pts:
            x1, y1 = pts[child][0] * w, pts[child][1] * h
            x2, y2 = pts[parent][0] * w, pts[parent][1] * h
            d.line([(x1, y1), (x2, y2)], fill=(90, 170, 255), width=3)

    # 再画关节点
    for name, (nx, ny) in pts.items():
        x, y = nx * w, ny * h
        r = 7 if name in ("hip", "head", "chest") else 5
        color = (255, 90, 90) if name in ("hip", "head", "chest", "root") \
            else (60, 200, 140)
        d.ellipse([x - r, y - r, x + r, y + r], fill=color,
                  outline=(255, 255, 255), width=2)

    # 角标
    try:
        f = ImageFont.truetype(r"C:\Windows\Fonts\msyh.ttc", 13)
    except Exception:
        f = ImageFont.load_default()
    for name, (nx, ny) in pts.items():
        x, y = nx * w, ny * h
        d.text((x + 8, y - 16), name, fill=(40, 60, 90), font=f)

    base.save(out_path, "PNG", optimize=True)


def build_skeleton(pts: dict, img_size) -> dict:
    bones = []
    for name, (nx, ny) in pts.items():
        bones.append({
            "name": name,
            "parent": PARENT.get(name),
            "x": nx,
            "y": ny,
            "length": 0,
        })
    # 按拓扑序：父在子前
    order, placed = [], set()
    def visit(n):
        if n in placed:
            return
        p = PARENT.get(n)
        if p:
            visit(p)
        placed.add(n)
        order.append(n)
    for b in bones:
        visit(b["name"])
    bones.sort(key=lambda b: order.index(b["name"]))

    return {
        "format": "yuban-skeleton-v1",
        "imageSize": {"w": img_size[0], "h": img_size[1]},
        "coordinateSystem": "normalized-0-1, origin top-left",
        "boneCount": len(bones),
        "bones": bones,
        "notes": [
            "坐标为归一化值（0~1），乘以图片宽高即为像素位置",
            "导入 Spine 时需转为居中坐标并翻转 Y 轴",
            "root 为单根骨骼，位于脚底中点",
            "左右以角色自身视角为准",
        ],
    }


def process(src: Path, out_dir: Path | None = None) -> dict | None:
    out_dir = out_dir or src.parent
    out_dir.mkdir(parents=True, exist_ok=True)
    stem = src.stem

    im = Image.open(src)
    pts, bb = estimate(im)
    if not pts:
        print(f"[fail] {src.name}: 未检测到主体")
        return None

    sk = build_skeleton(pts, im.size)
    sk_path = out_dir / f"{stem}__skeleton.json"
    sk_path.write_text(json.dumps(sk, ensure_ascii=False, indent=2),
                       encoding="utf-8")

    ann_path = out_dir / f"{stem}__rig.png"
    draw_annotated(im, pts, ann_path)
    print(f"[ok] {src.name}: {len(pts)} 骨 -> {sk_path.name}, {ann_path.name}")
    return sk


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--dir", default=None)
    ap.add_argument("--out-dir", default=None)
    a = ap.parse_args()

    files = []
    if a.dir:
        d = Path(a.dir)
        files = sorted(p for p in d.iterdir()
                       if p.suffix.lower() in (".png", ".jpg", ".webp"))
    files += [Path(p) for p in a.paths]
    if not files:
        print("用法: python rig_annotate.py <图片> | --dir <目录>")
        return

    od = Path(a.out_dir) if a.out_dir else None
    n = 0
    for f in files:
        if process(f, od):
            n += 1
    print(f"\n完成 {n}/{len(files)}")


if __name__ == "__main__":
    main()
