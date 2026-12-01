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

每个角色一个 `.ybrg` 包（ZIP，内含 `manifest.json`、`persona.json`、`portrait.png`、`poster.jpg`），
配套资源放在 `assets/persona/`：

| 文件 | 尺寸 | 用途 |
| --- | --- | --- |
| `<id>.png` | 512×512 | **应用内头像** — 独立构图（三分侧脸 + 氛围光斑），非立绘裁切 |
| `<id>_poster.jpg` | 1024×1536 | **立绘** — 点击预览时的大图展示 |
| `<id>_chibi.png` | 512 高 | **小人** — 透明背景，家园系统 / 悬浮桌宠 |
| `rig/<id>__skeleton.json` | — | 骨骼点坐标（16 关节） |
| `rig/<id>__rig.png` | — | 骨骼标注示意图 |

> **头像与立绘是分别绘制的**：立绘负责场景叙事与气势（预览页大图），
> 头像负责在小尺寸下依然抓眼（列表项、卡片、消息头像）。
> 头像以立绘为参考图生图，**严格保持同一套设计**（发型、服装、配饰不变），
> 只重新构图 —— 三分侧脸、背景光斑、方向性打光，避免证件照感。


### 分类

分类维度为**作品来源**，共 5 个：

| 分类 | 角色数 | 说明 |
| --- | --- | --- |
| 恋与制作人 | 5 | 叠纸游戏｜乙女向恋爱经营 |
| 恋与深空 | 5 | 叠纸游戏｜近未来 3D 恋爱 |
| 光与夜之恋 | 5 | 腾讯北极光｜女性向恋爱 |
| 原神 | 18 | 米哈游｜开放世界冒险 |
| AI拟人化 | 9 | 各家 AI 产品的拟人形象 |

> 每个角色另带 `roleCategory`（职业定位，如「商界总裁」「深海书虫」），
> 用于卡片副标题展示，**不作为分类**。

| AI 拟人化角色 | 职业定位 |
| --- | --- |
| Claude | 贵族大小姐 |
| GPT | 白龙御姐 |
| DeepSeek | 深海书虫 |
| Gemini | 猫系少女 |
| GLM | 狐狸女仆 |
| 豆包 | 全能班长 |
| Kimi | 音乐少女 |
| 千问 | 江南千金 |
| Grok | 毒舌女王 |


**AI 拟人角色授权分三种**：

| 授权 | 角色 | 可商用 |
| --- | --- | --- |
| `LicenseRef-Yuban-Original`（按文字设定自绘） | Claude、GPT、Kimi | ✅ |
| `LicenseRef-Yuban-Original`（按官方图标自绘） | 豆包 | ❌（豆包图标为字节跳动品牌资产） |
| `CC-BY-NC-SA-4.0`（CrossPet 立绘衍生） | DeepSeek、Gemini、GLM、千问、Grok | ❌ |

> **海报与小人形态不同**：海报（`_poster.jpg`）保留角色的元素特征
> ——鲸鱼鳍耳、猫耳、狐尾、龙角等；小人（`_chibi.png`）全部**化形为人形**，
> 不含任何兽耳、尾巴、角、眼罩，便于家园系统与桌宠使用。
> 索引中 `chibiForm: "humanized"` 标记此项。

![九位 AI 拟人角色](docs/images/ai-girls.jpg)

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

**当前可商用（3 条）**：Claude、GPT、Kimi。
依据公开外观设定以文字描述独立绘制，不使用、不改编第三方立绘。

**当前仅非商用（39 条）**：
- 恋与制作人 / 恋与深空 / 光与夜之恋 / 原神 等 33 位游戏角色
  （著作权归叠纸 / 腾讯 / 米哈游，未获授权）
- DeepSeek、Gemini、GLM、千问、Grok 5 位（CrossPet 立绘衍生，CC BY-NC-SA 4.0）
- 豆包 1 位（按官方图标自绘，但图标为字节跳动品牌资产）

> 宣传时请注意：AI 拟人角色虽为自绘，但所拟人化的产品名称与商标归各自公司所有，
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

`AI拟人化` 分类下的九位 AI 拟人角色，按素材来源分两类：

**一、自绘（可商用）**——Claude、GPT、Kimi
依据公开的角色外观描述（发色、瞳色、服饰、配饰、气质等客观特征）
以文字描述独立绘制，不使用、不改编任何第三方立绘。
授权：`LicenseRef-Yuban-Original`。

**二、CrossPet 衍生（非商用）**——DeepSeek、Gemini、GLM、千问、Grok
以开源项目 [CrossPet](https://github.com/lokicorvus/crosspet) 的角色立绘为参考，
经图生图改编而成，属其**衍生作品**，遵循
**[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans)**：

- **署名**：注明 CrossPet 及下列原作者
- **非商业性使用**：不得用于商业目的（含收取服务器费）
- **相同方式共享**：衍生作品须以 CC BY-NC-SA 4.0 发布

**三、按官方图标自绘（非商用）**——豆包
形象参考豆包官方 App 图标（深棕妹妹头 + 红围巾）与公开设定重新绘制，
不使用 CrossPet 立绘。授权：`LicenseRef-Yuban-Original`；
因豆包名称与图标为字节跳动品牌资产，故不纳入付费集合。

**形象创意来源**

| 角色 | 形象来源 |
| --- | --- |
| DeepSeek | 原型「溟月」：上善无形；深蓝女仆鲸鱼娘：B 站 ZipZipPipe |
| GPT | 「御姐白龙」：B 站 ZipZipPipe |
| GLM | 黑狐狸女仆：B 站 ZipZipPipe |
| 千问 | 国风千金：B 站 ZipZipPipe |
| Kimi | 月亮音乐小女仆：B 站 ZipZipPipe |
| Grok | 哥特小恶魔女王：B 站 ZipZipPipe |
| Gemini | 社区流行的 Gemini 拟人设定（猫耳、异色瞳、四芒星发饰） |
| Claude | 社区流行的 Claude 拟人设定（铜橙长发、橙花发饰、书） |
| 豆包 | 豆包官方 App 图标 + 社区设定（妹妹头、天然呆、老好人） |

「Claude」「GPT」「ChatGPT」「DeepSeek」「Gemini」「GLM」「Qwen」「千问」
「Grok」「xAI」「Kimi」「月之暗面」「豆包」「字节跳动」是各自公司的商标。
本仓库为非官方同人项目，与 Anthropic、OpenAI、DeepSeek、Google、智谱、
字节跳动、月之暗面、阿里巴巴、xAI 无关。

若你是版权方或原作者并希望移除相关内容，请提 issue，我们会在收到通知后立即下线。
