# yb-market

屿伴仓库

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

### 分类（按性格 / 主题）

分类维度统一为**性格**，便于 App 按人格气质筛选，而非按作品来源；
AI 产品拟人化角色单独归入 **AI拟人化** 一类。

| 分类 | 角色 | 作品 |
| --- | --- | --- |
| **原创样例** | 小肥鱼 | DeepSeek 拟人（自有原创，CC0） |
| **AI拟人化** | Claude娘 | Anthropic Claude 拟人（CrossPet） |
| **AI拟人化** | GPT娘 | OpenAI GPT 拟人（CrossPet） |
| **AI拟人化** | DeepSeek娘 | DeepSeek 拟人（CrossPet） |
| **AI拟人化** | Gemini娘 | Google Gemini 拟人（CrossPet） |
| **AI拟人化** | GLM娘 | 智谱 GLM 拟人（CrossPet） |
| **AI拟人化** | 豆包娘 | 字节跳动豆包 拟人（CrossPet） |
| **AI拟人化** | Kimi娘 | 月之暗面 Kimi 拟人（CrossPet） |
| **AI拟人化** | 千问娘 | 阿里通义千问 拟人（CrossPet） |
| **AI拟人化** | Grok娘 | xAI Grok 拟人（CrossPet） |
| 强势掌控 | 李泽言 | 恋与制作人 |
| 温文深沉 | 许墨 | 恋与制作人 |
| 寡言守护 | 白起 | 恋与制作人 |
| 阳光粘人 | 周棋洛 | 恋与制作人 |
| 叛逆少年 | 凌肖 | 恋与制作人 |
| 清冷守护 | 沈星回 | 恋与深空 |
| 清冷克制 | 黎深 | 恋与深空 |
| 艺术浪漫 | 祁煜 | 恋与深空 |
| 危险掌控 | 秦彻 | 恋与深空 |
| 温柔守护 | 夏以昼 | 恋与深空 |
| 商界掌控 | 陆沉 | 光与夜之恋 |
| 张扬自由 | 萧逸 | 光与夜之恋 |
| 傲娇毒舌 | 齐司礼 | 光与夜之恋 |
| 张扬傲娇 | 查理苏 | 光与夜之恋 |
| 温柔青梅 | 夏鸣星 | 光与夜之恋 |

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
| `persona/commercial-index.json` | **仅可商用条目**，付费集合请只拉这个 | 1 |

每个条目都带 `commercialUse` 字段：

- `true` — 可随付费服务（**含收取服务器费**）分发
- `false` — 仅限免费、非商业场景

> **注意**：Creative Commons 对「非商业（NC）」的定义包含「主要指向商业利益或金钱报酬」。
> **收取服务器费通常被认定为商业性使用**，因此所有 `CC BY-NC*` 授权条目
> 与未获官方授权的同人角色，均标记为 `commercialUse: false`，不得纳入付费集合。

当前可商用条目仅 `小肥鱼`（自有原创，CC0）。若要让更多角色进入付费集合，
需要满足以下之一：替换为完全自有的美术与设定，或取得原权利人的书面商业授权。

## 版权声明

`persona/` 下与《恋与制作人》《恋与深空》《光与夜之恋》相关的角色均为
**粉丝二创（同人）**作品，依据公开的官方设定蒸馏整理，仅供学习交流与私人使用，
**不得用于任何商业用途**。

- 《恋与制作人》《恋与深空》角色及相关美术资源著作权归**芜湖叠纸网络科技有限公司**所有
- 《光与夜之恋》角色及相关美术资源著作权归**深圳市腾讯计算机系统有限公司**所有

### AI 拟人化角色（CrossPet）

`AI拟人化` 分类下的九位 AI 娘，其**角色立绘与角色设定**来自开源项目
**[CrossPet](https://github.com/lokicorvus/crosspet)**，采用
**[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh-hans)**
（署名 · 非商业性使用 · 相同方式共享）授权。使用这些素材须遵守：

- **署名**：注明 CrossPet 及下列原作者
- **非商业性使用**：不得用于商业目的
- **相同方式共享**：基于这些素材的衍生作品也须以 CC BY-NC-SA 4.0 发布

**原作者与来源**

| 角色 | 设定来源 |
| --- | --- |
| DeepSeek娘 | 原型「溟月」：上善无形（CC BY-NC-SA 4.0）；深蓝女仆鲸鱼娘：B 站 ZipZipPipe |
| GPT娘 | 「御姐白龙」：B 站 ZipZipPipe |
| GLM娘 | 黑狐狸女仆：B 站 ZipZipPipe（「心机涨价狐」性格为 CrossPet 二创） |
| 千问娘 | 国风千金：B 站 ZipZipPipe（「温柔大方的千金」性格为 CrossPet 二创） |
| Kimi娘 | 月亮音乐小女仆：B 站 ZipZipPipe（「拉小提琴的音乐少女」性格为 CrossPet 二创） |
| 豆包娘 | 抱头套的豆包娘：B 站 ZipZipPipe（「嘴甜认错快的生活小帮手」性格为 CrossPet 二创） |
| Grok娘 | 哥特小恶魔女王：B 站 ZipZipPipe（「爱查证、爱抬杠的小恶魔」性格为 CrossPet 二创） |
| Gemini娘 | 社区流行的 Gemini 娘设定（猫耳、异色瞳、四芒星发饰） |
| Claude娘 | 社区流行的 Claude 娘设定（铜橙色长发、橙花发饰、书） |

「Claude」「GPT」「ChatGPT」「DeepSeek」「Gemini」「GLM」「Qwen」「千问」
「Grok」「xAI」「Kimi」「月之暗面」「豆包」「字节跳动」是各自公司的商标。
本仓库为非官方同人项目，与 Anthropic、OpenAI、DeepSeek、Google、智谱、
字节跳动、月之暗面、阿里巴巴、xAI 无关。

若你是版权方或原作者并希望移除相关内容，请提 issue，我们会在收到通知后立即下线。
