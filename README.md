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

### 字段说明

`manifest.json`

| 字段 | 说明 |
| --- | --- |
| `format` / `formatVersion` | 固定 `yuban-persona-portrait` / `1` |
| `id` | 唯一标识，与文件名一致 |
| `version` | 语义化版本 |
| `name` / `description` | 显示名与一句话简介 |
| `thumbnail` | 缩略图相对路径 |
| `category` | 分类，供 App 筛选 |
| `character` | 角色设定（来源、原名、生日/身高/年龄/Evol/身份/CV 等） |
| `assets` | 头像与 Q 版小人路径 |
| `disclaimer` | 版权声明 |

`persona.json`

| 字段 | 说明 |
| --- | --- |
| `description` | 人格正文（分「怎么说话 / 自己的生活 / 相处 / 边界」四段） |
| `traits` | 性格四维：warmth / playfulness / directness / curiosity，取值 0–1 |
| `speech` | 句长、表情使用率、口头禅、忌讳 |
| `sceneStatus` | 各状态下的气泡文案：thinking / typing / photo / busy / weak / networkError / sendFailed / idle |
| `appearance` | 外貌描写（供生成与展示） |
| `vibeTags` / `roleCategory` | 气质标签与角色定位 |
| `backstory` | 背景故事 |

## 版权声明

`persona/` 下与《恋与制作人》相关的角色（李泽言、许墨、白起、周棋洛、凌肖）
为**粉丝二创（同人）**作品，依据公开的官方设定蒸馏整理，仅供学习交流与私人使用，
**不得用于任何商业用途**。原角色、剧情设定及相关美术资源的著作权
归**芜湖叠纸网络科技有限公司**所有。如有侵权，请联系删除。

若你是版权方并希望移除相关内容，请提 issue，我们会在收到通知后立即下线。
