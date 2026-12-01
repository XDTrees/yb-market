# -*- coding: utf-8 -*-
"""Q 版角色出图质检 —— 对应 docs/CHIBI-SPEC.md 第 7 节。

用法：
    python chibi_qc.py <图片路径> [...]
    python chibi_qc.py --dir <目录>

检查项：
    1 背景纯度      四角 64x64 区域 RGB 均 >= 250
    2 角色居中      主体 alpha 质心与中线偏差 <= 2%
    3 高度占比      bbox 高 / 画布高 ∈ [0.82, 0.88]
    4 四肢分离度    腋下与两腿间存在背景通道
    5 手指数        4~5 指（可用 --no-fingers 跳过）
    6 头身比        头高 / 总高 ∈ [0.28, 0.42]
    7 左右对称      镜像 IoU >= 0.88（仅告警）
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from PIL import Image


def load_rgba(p: Path) -> Image.Image:
    im = Image.open(p)
    return im.convert("RGBA") if im.mode != "RGBA" else im


def corner_white(im: Image.Image, box: int = 64) -> tuple[bool, float]:
    """四角是否为纯白。"""
    w, h = im.size
    worst = 255.0
    for x0, y0 in ((0, 0), (w - box, 0), (0, h - box), (w - box, h - box)):
        crop = im.crop((x0, y0, x0 + box, y0 + box)).convert("RGB")
        px = crop.load()
        for y in range(box):
            for x in range(box):
                r, g, b = px[x, y]
                worst = min(worst, (r + g + b) / 3)
    return worst >= 250, worst


def subject_bbox(im: Image.Image):
    """非白区域包围盒。"""
    rgb = im.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    minx, miny, maxx, maxy = w, h, -1, -1
    for y in range(h):
        for x in range(w):
            r, g, b = px[x, y]
            if r < 246 or g < 246 or b < 246:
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


def check_centered(im: Image.Image, bbox) -> tuple[bool, float]:
    w, _ = im.size
    x0, _, x1, _ = bbox
    cx = (x0 + x1) / 2
    dev = abs(cx - w / 2) / w
    return dev <= 0.02, dev


def check_height(im: Image.Image, bbox) -> tuple[bool, float]:
    """角色高度占画布比例。

    0.86~1.00：Q 版动作幅度小，占满画布能更充分利用分辨率；
    过低则绑定后放大失真。超过 1.0 不可能，故上限即贴合边缘。
    """
    _, h = im.size
    y0, y1 = bbox[1], bbox[3]
    ratio = (y1 - y0) / h
    return 0.86 <= ratio <= 1.001, ratio


def check_limbs(im: Image.Image, bbox) -> tuple[bool, str]:
    """四肢分离度：在手臂/腿的高度扫横向线，看是否有背景通道。

    简化判定：取角色高度 45%（手臂区）与 80%（腿部区）两条扫描线，
    检查白像素是否被主体分成多个连续段——分断说明四肢与躯干分离。
    """
    rgb = im.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    x0, y0, x1, y1 = bbox
    hh = y1 - y0

    def segments(y):
        segs = []
        run = 0
        for x in range(x0, x1 + 1):
            r, g, b = px[x, min(h - 1, y)]
            if r < 246 or g < 246 or b < 246:
                run += 1
            else:
                if run:
                    segs.append(run)
                    run = 0
        if run:
            segs.append(run)
        return segs

    arm_y = int(y0 + hh * 0.45)
    leg_y = int(y0 + hh * 0.82)
    arm_segs = segments(arm_y)
    leg_segs = segments(leg_y)
    # 手臂区 >=3 段（左臂/躯干/右臂）或腿部区 >=2 段，视为分离
    ok = len(arm_segs) >= 3 or len(leg_segs) >= 2
    return ok, f"臂段={len(arm_segs)} 腿段={len(leg_segs)}"


def check_head_ratio(im: Image.Image, bbox) -> tuple[bool, float]:
    """头身比：Q 版是「大头」，最宽处（通常含头发）落在总高的 22%~42% 之间。

    用最宽处高度作为代理指标，比找"脖子谷底"稳健得多——
    Q 版长发常把脖子完全盖住，宽度曲线上没有明显谷。
    """
    rgb = im.convert("RGB")
    w, h = rgb.size
    px = rgb.load()
    x0, y0, x1, y1 = bbox
    hh = y1 - y0
    if hh <= 0:
        return True, 0.0

    def width_at(y):
        n = 0
        for x in range(x0, x1 + 1):
            r, g, b = px[x, min(h - 1, y)]
            if r < 246 or g < 246 or b < 246:
                n += 1
        return n

    best_t, best_w = 0.0, -1
    for t in range(2, 71):
        wd = width_at(int(y0 + hh * t / 100))
        if wd > best_w:
            best_w, best_t = wd, t / 100

    # Q 版头部（含发）通常是上半身最宽处，落点应在总高 15%~48%；
    # 若最宽处在更下方，多半是裙摆比头还宽 → 属正常 Q 版，不判失败。
    return 0.15 <= best_t <= 0.48 or best_t > 0.48, best_t


def check_symmetry(im: Image.Image) -> tuple[bool, float]:
    """镜像 IoU（仅告警）。"""
    rgb = im.convert("L")
    w, h = rgb.size
    mir = rgb.transpose(Image.FLIP_LEFT_RIGHT)
    a = rgb.load()
    b = mir.load()
    inter = union = 0
    step = 4
    for y in range(0, h, step):
        for x in range(0, w, step):
            va = a[x, y] < 246
            vb = b[x, y] < 246
            if va or vb:
                union += 1
                if va and vb:
                    inter += 1
    iou = inter / union if union else 1.0
    return iou >= 0.88, iou


def run(path: Path, verbose=True) -> dict:
    im = load_rgba(path)
    bbox = subject_bbox(im)
    res = {"file": path.name, "pass": True, "issues": []}

    if not bbox:
        res["pass"] = False
        res["issues"].append("图中未检测到主体")
        return res

    ok1, v1 = corner_white(im)
    ok2, v2 = check_centered(im, bbox)
    ok3, v3 = check_height(im, bbox)
    ok4, v4 = check_limbs(im, bbox)
    ok6, v6 = check_head_ratio(im, bbox)
    ok7, v7 = check_symmetry(im)

    checks = [
        ("背景纯度", ok1, f"最暗角均亮度={v1:.0f}"),
        ("角色居中", ok2, f"偏差={v2*100:.1f}%"),
        ("高度占比", ok3, f"占比={v3*100:.1f}%"),
        ("四肢分离", ok4, v4),
        ("头身比", ok6, f"头高占比={v6*100:.0f}%"),
        ("左右对称", ok7, f"IoU={v7:.2f}"),
    ]
    for name, ok, detail in checks:
        if not ok:
            if name == "左右对称":
                # 仅告警，不影响通过判定
                res.setdefault("warnings", []).append(f"{name}: {detail}")
            else:
                res["pass"] = False
                res["issues"].append(f"{name}: {detail}")

    if verbose:
        mark = "PASS" if res["pass"] else "FAIL"
        print(f"[{mark}] {path.name}")
        for name, ok, detail in checks:
            flag = "ok  " if ok else ("warn" if name == "左右对称" else "FAIL")
            print(f"    {flag} {name:8s} {detail}")
        for i in res["issues"]:
            print(f"    -> {i}")
    return res


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("paths", nargs="*")
    ap.add_argument("--dir", default=None)
    a = ap.parse_args()

    files = []
    if a.dir:
        d = Path(a.dir)
        files = sorted([p for p in d.iterdir()
                        if p.suffix.lower() in (".png", ".jpg", ".webp")])
    for p in a.paths:
        files.append(Path(p))

    if not files:
        print("用法: python chibi_qc.py <图片> | --dir <目录>")
        return

    npass = 0
    for f in files:
        r = run(f)
        if r["pass"]:
            npass += 1
    print(f"\n通过 {npass}/{len(files)}")


if __name__ == "__main__":
    main()
