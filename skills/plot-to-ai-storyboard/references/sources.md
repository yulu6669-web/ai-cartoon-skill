# 方法来源（v1.1）

本技能 v1.1 的镜头设计与提示词规则，参考了 2026-12-29 通过 `find-skills` 找到并核验的公开 Agent Skills。下面的项目只作为方法论对照；本技能没有安装它们，也没有把它们的全文或代码直接复制进来。规则已改写并合并进本技能自己的流程。

| 技能 | 来源与许可 | 参考点 |
|---|---|---|
| `short-drama-storyboard` | [zenstory-ai/drama-skills](https://github.com/zenstory-ai/drama-skills) · MIT · 6.7K installs · 6.4K stars | 镜头目的、起点→动作→终点、接招反应、景别呼吸、对白切法、群戏空间、首尾帧、改稿编号 |
| `cinematography` | [fal-ai-community/skills](https://github.com/fal-ai-community/skills) · MIT · 2.5K installs · 301 stars | 景别/镜头/光线/运动写具体、一个视频提示词一镜、镜头物理可行性、质量检查 |
| `prompt-engineering-patterns` | [wshobson/agents](https://github.com/wshobson/agents) · MIT · 26.4K installs · 44K stars | 具体胜于空泛、可验证/迭代、版本化与模板化 |
| `film-storyboard-skill` | [RainLib/AI-Storyboard](https://github.com/RainLib/AI-Storyboard) · GPL-3.0 · 415 installs · 65 stars | 只作通用电影分镜方法对照（beat、4C、连贯与转场）；未复制正文/代码 |

`find-skills` 的搜索流程和环境说明来自 [vercel-labs/skills](https://github.com/vercel-labs/skills) · MIT。

## 许可证提示

- `short-drama-storyboard`、`cinematography`、`prompt-engineering-patterns` 均为 MIT。
- `film-storyboard-skill` 为 GPL-3.0；本技能只吸收通用电影原则，没有复制其文件、长段文字或代码。若要直接复用其内容或代码，应重新评估许可证。
- 第三方技能的安装、更新、复制仍应由用户明确确认；本技能只把公开方法用于改进自己的规则。

## v1.1 变化

- 新增“镜头目的”和“起点→动作→终点”，要求每个 4 秒时间段只承担一个主要动作和一个反应。
- 新增镜头规格：景别、水平角度、机位高度、焦段、运镜；运动必须写起止落点。
- 新增对白切分、接招反应、沉默镜、群戏调度与前景/后景层次。
- 新增首帧/尾帧的“起点/终点”写法：首帧不画结果、静态首帧不写运动、不写画外人物、不写分镜调度黑话。
- 新增场景视角匹配、同一机位首帧派生、换向时列画面从左到右陈设。
- 新增转场语法：动作顺接、匹配剪辑、叠化、淡黑、冲击切。
- 新增 4C、提示词长度、提示词优先级、提示词自检和改稿编号规则。
- 与旧版完整兼容：12 镜 × 15 秒、四段时间轴、角色标签、轴线、首尾帧、接缝表的原有约束继续有效。
