# yb-market

屿伴仓库

![人格画像总览](docs/images/overview.jpg)

共 **42 位**人格画像：恋与制作人 5 · 恋与深空 5 · 光与夜之恋 5 · 原神 18 · AI 拟人化 9。

## 目录结构

| 目录 | 说明 | 格式 |
| --- | --- | --- |
| `persona/` | 人格画像 | `.ybrg` |
| `workshop/` | 巧工 | `.ybqg` |

## 人格画像（persona）

每个角色一个 `.ybrg` 包（ZIP，内含 `manifest.json`、`persona.json`、`portrait.png`），
配套资源放在 `assets/persona/`：

- `<id>.png` — 商店缩略图，512×512 方形头像
- `<id>_chibi.png` — Q 版全身小人，透明背景，供家园系统导入小角色

### 分类（性格族 + 专题）

分类维度为**性格族**，便于 App 按人格气质筛选；AI 产品拟人化单独归为专题分类。

| 分类 | 角色 | 说明 |
| --- | --- | --- |
| **AI拟人化**（9） | Claude娘、GPT娘、DeepSeek娘、Gemini娘、GLM娘、豆包娘、Kimi娘、千问娘、Grok娘 | 专题分类 |
| 狡黠张扬（6） | 萧逸、查理苏、温迪、芙宁娜、达达利亚、八重神子 | 爱玩爱撩，锋芒外露 |
| 活泼热烈（5） | 周棋洛、胡桃、宵宫、可莉、妮露 | 情绪外放，能量强 |
| 冷峻寡言（4） | 白起、黎深、迪卢克、优菈 | 情绪深藏，行动多于言语 |
| 温柔守护（4） | 夏以昼、甘雨、神里绫华、琴 | 以照顾他人为本能 |
| 强势掌控（3） | 李泽言、刻晴、凝光 | 说一不二，习惯主导 |
| 威严孤高（3） | 沈星回、秦彻、雷电将军 | 气场压人，独自承担 |
| 温柔灵动（3） | 祁煜、夏鸣星、纳西妲 | 柔和聪慧，带孩子气 |
| 沉静渊博（2） | 许墨、钟离 | 从容博识，话少而重 |
| 优雅从容（2） | 陆沉、齐司礼 | 举止得体，锋芒藏于礼数 |
| 傲娇嘴硬（1） | 凌肖 | 嘴上不认输，行动诚实 |

**作品分布**：恋与制作人 5 · 恋与深空 5 · 光与夜之恋 5 · 原神 18 · AI 拟人化 9

### 字段说明

`manifest.json`

| 字段 | 说明 |
| --- | --- |
| `format` / `formatVersion` | 固定 `yuban-persona-portrait` / `1` |
| `id` | 唯一标识，与文件名一致 |
| `version` | 语义化版本 |
| `name` / `description` | 显示名与一句话简介 |
| `thumbnail` | 缩略图相对路径 |
| `category` | 性格分类，供 App 筛选 |
| `character` | 角色设定（作品来源、著作权方、原名、生日/身高/年龄/Evol/身份/CV 等） |
| `assets` | 头像与 Q 版小人路径 |
| `disclaimer` | 版权声明 |

`persona.json`

| 字段 | 说明 |
| --- | --- |
| `description` | 人格正文（分「怎么说话 / 自己的生活 / 相处 / 边界」四段） |
| `traits` | 性格四维：warmth / playfulness / directness / curiosity，取值 0–1 |
| `speech` | 句长、表情使用率、口头禅、忌讳 |
| `examples` | **示例对话**：5 组，覆盖日常 / 关心 / 别扭 / 危机 / 坦白，最后一组为短信风格 |
| `sceneStatus` | 各状态下的气泡文案：thinking / typing / photo / busy / weak / networkError / sendFailed / idle |
| `appearance` | 外貌描写（供生成与展示） |
| `vibeTags` / `roleCategory` | 气质标签与角色定位 |
| `backstory` | **故事背景**：来源、经历、隐藏设定与情感动机 |
| `profile` | 详细设定档案 |

### 蒸馏方法

参考 SillyTavern Character Card V2 与 Chub 的角色卡规范：

- `description` 承载**客观设定**（身份、经历、能力），不写成第二篇传记
- `traits` + `speech` 承载**行为约束**（性格数值、句长、口头禅、忌讳）
- `examples` 承载**语感**（多情绪档位的实际对话，比形容词更能定住人格）
- `backstory` 承载**动机**（他为什么是现在这个样子）
- 「边界」一项专门记录角色**不会做的事**——这比"他会说什么甜话"更能防止跑偏

## 商用说明（重要）

本仓库以**两套索引**区分使用场景，请按你的商业模式选择：

| 索引 | 用途 | 条目数 |
| --- | --- | --- |
| `persona/index.json` | 全部内容，含仅限非商用条目 | 25 |
| `persona/commercial-index.json` | **仅可商用条目**，付费集合请只拉这个 | 10 |

每个条目都带 `commercialUse` 字段：

- `true` — 可随付费服务（**含收取服务器费**）分发
- `false` — 仅限免费、非商业场景

> **注意**：Creative Commons 对「非商业（NC）」的定义包含「主要指向商业利益或金钱报酬」。
> **收取服务器费通常被认定为商业性使用**，因此未获授权或采用 NC 协议的条目
> 一律标记为 `commercialUse: false`，不得纳入付费集合。

**当前可商用（9 条）**：九位 AI 娘。
其形象已全部**依据公开外观设定独立重绘**，不使用、不改编任何第三方立绘，
故可随付费服务分发。

**当前仅非商用（33 条）**：恋与制作人、恋与深空、光与夜之恋、原神中的角色。
角色与美术著作权归原厂（叠纸 / 腾讯 / 米哈游），未获授权，付费分发风险极高。

> 宣传时请注意：AI 娘虽为自绘，但所拟人化的产品名称与商标归各自公司所有，
> 请勿暗示与 Anthropic、OpenAI、DeepSeek、Google、智谱、字节跳动、
> 月之暗面、阿里巴巴、xAI 存在官方关联。

### 骨骼点标注

**全部 42 位角色均已生成骨骼标注**，位于 `assets/persona/rig/`：

| 文件 | 内容 |
| --- | --- |
| `<id>__skeleton.json` | 16 个关节点的归一化坐标（0~1）+ 父级关系 + 坐标系说明 |
| `<id>__rig.png` | 带关节标记与骨骼连线的示意图，供人工核对 |

16 个关节点：`root` `hip` `spine` `chest` `neck` `head`
`shoulder_l/r` `arm_l/r_upper` `arm_l/r_lower` `leg_l/r_upper` `leg_l/r_lower`

> 标注为**自动估算**，可直接作为 Spine / Live2D 绑定的初始骨架，
> 但手臂被宽袍或大袖遮挡的角色（如钟离），横向位置是比例推断值，
> 需在绑定软件里手工微调。

![骨骼标注示例](docs/images/rig-sample.jpg)

生成工具：[`tools/rig_annotate.py`](../tools/rig_annotate.py)

```bash
python tools/rig_annotate.py assets/persona/<id>_chibi.png --out-dir assets/persona/rig
```

## 版权声明

`persona/` 下的游戏角色均为**粉丝二创（同人）**作品，依据公开的官方设定蒸馏整理，
仅供学习交流与私人使用，**不得用于任何商业用途**。

| 作品 | 著作权方 | 条目数 |
| --- | --- | --- |
| 恋与制作人 / 恋与深空 | 芜湖叠纸网络科技有限公司 | 10 |
| 光与夜之恋 | 深圳市腾讯计算机系统有限公司 | 5 |
| 原神 | 米哈游（miHoYo / HoYoverse） | 18 |

### AI 拟人化角色

`AI拟人化` 分类下的九位 AI 娘，其**外观设计参照社区公开的角色形象描述**
（发色、瞳色、服饰、配饰、气质等客观特征），**美术由本项目独立绘制**，
不使用、不改编 CrossPet 或其他第三方的立绘素材。

因此这九位采用自有授权（`LicenseRef-Yuban-Original`），可随付费服务分发。

**设定参考与致谢**

角色形象的最初创意来自社区对 AI 产品的拟人化二创，特此致谢：

| 角色 | 形象创意来源 |
| --- | --- |
| DeepSeek娘 | 原型「溟月」：上善无形；深蓝女仆鲸鱼娘：B 站 ZipZipPipe |
| GPT娘 | 「御姐白龙」：B 站 ZipZipPipe |
| GLM娘 | 黑狐狸女仆：B 站 ZipZipPipe |
| 千问娘 | 国风千金：B 站 ZipZipPipe |
| Kimi娘 | 月亮音乐小女仆：B 站 ZipZipPipe |
| 豆包娘 | 抱头套的豆包娘：B 站 ZipZipPipe |
| Grok娘 | 哥特小恶魔女王：B 站 ZipZipPipe |
| Gemini娘 | 社区流行的 Gemini 娘设定（猫耳、异色瞳、四芒星发饰） |
| Claude娘 | 社区流行的 Claude 娘设定（铜橙长发、橙花发饰、书） |

另可参考开源项目 [CrossPet](https://github.com/lokicorvus/crosspet)
（其立绘为 CC BY-NC-SA 4.0，本项目未使用其素材）。

「Claude」「GPT」「ChatGPT」「DeepSeek」「Gemini」「GLM」「Qwen」「千问」
「Grok」「xAI」「Kimi」「月之暗面」「豆包」「字节跳动」是各自公司的商标。
本仓库为非官方同人项目，与 Anthropic、OpenAI、DeepSeek、Google、智谱、
字节跳动、月之暗面、阿里巴巴、xAI 无关。

若你是版权方或原作者并希望移除相关内容，请提 issue，我们会在收到通知后立即下线。
