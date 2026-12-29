# 方法来源（v1.2）

本技能 v1.1 的镜头设计与提示词规则，参考了 2026-12-29 通过 `find-skills` 找到并核验的公开 Agent Skills。下面的项目只作为方法论对照；本技能没有安装它们，也没有把它们的全文或代码直接复制进来。规则已改写并合并进本技能自己的流程。

| 技能 | 来源与许可 | 参考点 |
|---|---|---|
| `short-drama-storyboard` | [zenstory-ai/drama-skills](https://github.com/zenstory-ai/drama-skills) · MIT · 6.7K installs · 6.4K stars | 镜头目的、起点→动作→终点、接招反应、景别呼吸、对白切法、群戏空间、首尾帧、改稿编号 |
| `cinematography` | [fal-ai-community/skills](https://github.com/fal-ai-community/skills) · MIT · 2.5K installs · 301 stars | 景别/镜头/光线/运动写具体、一个视频提示词一镜、镜头物理可行性、质量检查 |
| `prompt-engineering-patterns` | [wshobson/agents](https://github.com/wshobson/agents) · MIT · 26.4K installs · 44K stars | 具体胜于空泛、可验证/迭代、版本化与模板化 |
| `film-storyboard-skill` | [RainLib/AI-Storyboard](https://github.com/RainLib/AI-Storyboard) · GPL-3.0 · 415 installs · 65 stars | 只作通用电影分镜方法对照（beat、4C、连贯与转场）；未复制正文/代码 |

`find-skills` 的搜索流程和环境说明来自 [vercel-labs/skills](https://github.com/vercel-labs/skills) · MIT。

## v1.2 案例来源

用户提供的 30 秒 AI 视频《禁咒》与同名提示词文档（2026-12-29）。v1.2 通过抽帧、逐镜中点对照和场景切点检测，反向总结了 3–4 秒特效镜、关键动作可见性、全局锁/镜头矛盾、模型参数分离、精确切点和音频策略等规则。案例的具体素材没有复制进本仓库；可复用的规则见 `vfx-shortform.md`。

## 许可证提示

- `short-drama-storyboard`、`cinematography`、`prompt-engineering-patterns` 均为 MIT。
- `film-storyboard-skill` 为 GPL-3.0；本技能只吸收通用电影原则，没有复制其文件、长段文字或代码。若要直接复用其内容或代码，应重新评估许可证。
- 第三方技能的安装、更新、复制仍应由用户明确确认；本技能只把公开方法用于改进自己的规则。

## v1.2 变化

- 新增 `vfx-shortform.md`：3–4 秒特效/动作短片模式、30 秒案例反推、全局锁骨架、特效主体优先、关键动作可见性、模型参数分离、矛盾检查、切点后剪、音频策略。
- 新增 `templates/3秒特效镜头卡.md`。
- 全局锁要求重复关键锚点，并与分镜指令做矛盾检查。
- 更新检查器：支持 `（3秒）` 等短镜时间轴，提示模型控制词和典型约束冲突。
- 新增 `tests/smoke_vfx_shortform.md` 测试样本。
- 15 秒 ×12 镜的剧情模式保持默认，与 v1.1 完全兼容。

## v1.1 变化

- 新增“镜头目的”和“起点→动作→终点”，要求每个 4 秒时间段只承担一个主要动作和一个反应。
- 新增镜头规格：景别、水平角度、机位高度、焦段、运镜；运动必须写起止落点。
- 新增对白切分、接招反应、沉默镜、群戏调度与前景/后景层次。
- 新增首帧/尾帧的“起点/终点”写法：首帧不画结果、静态首帧不写运动、不写画外人物、不写分镜调度黑话。
- 新增场景视角匹配、同一机位首帧派生、换向时列画面从左到右陈设。
- 新增转场语法：动作顺接、匹配剪辑、叠化、淡黑、冲击切。
- 新增 4C、提示词长度、提示词优先级、提示词自检和改稿编号规则。
- 与旧版完整兼容：12 镜 × 15 秒、四段时间轴、角色标签、轴线、首尾帧、接缝表的原有约束继续有效。
