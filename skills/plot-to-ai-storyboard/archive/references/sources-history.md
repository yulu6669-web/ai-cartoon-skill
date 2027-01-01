# 方法来源（v9.0.0）
> 历史记录：本页旧版本条目/旧文件名只作来源记录；旧文档已移到 `archive/`，不代表当前规则。当前规则见 `SKILL.md` 与 `/references/` 活动文档。


本技能的镜头设计与提示词规则，参考了通过 `find-skills` 找到并核验的公开 Agent Skills、官方视频模型提示词指南和用户案例。下面的项目只作为方法论对照；本技能没有安装它们，也没有把它们的全文或代码直接复制进来。规则已改写并合并进本技能自己的流程。

| 技能 | 来源与许可 | 参考点 |
|---|---|---|
| `short-drama-storyboard` | [zenstory-ai/drama-skills](https://github.com/zenstory-ai/drama-skills) · MIT · 6.7K installs · 6.4K stars | 镜头目的、起点→动作→终点、接招反应、景别呼吸、对白切法、群戏空间、首尾帧、改稿编号 |
| `cinematography` | [fal-ai-community/skills](https://github.com/fal-ai-community/skills) · MIT · 2.5K installs · 301 stars | 景别/镜头/光线/运动写具体、镜头物理可行性、质量检查 |
| `prompt-engineering-patterns` | [wshobson/agents](https://github.com/wshobson/agents) · MIT · 26.4K installs · 44K stars | 具体胜于空泛、可验证/迭代、版本化与模板化 |
| `film-storyboard-skill` | [RainLib/AI-Storyboard](https://github.com/RainLib/AI-Storyboard) · GPL-3.0 · 415 installs · 65 stars | 只作通用电影分镜方法对照（beat、4C、连贯与转场）；未复制正文/代码 |

`find-skills` 的搜索流程和环境说明来自 [vercel-labs/skills](https://github.com/vercel-labs/skills) · MIT。

## v2.5.0 外部资料（2027-01-01）

| 来源 | 许可/性质 | 参考点 |
|---|---|---|
| [Kling 4.5 首帧/首尾帧与多图参考接口](https://kling.ai/document-api/api/video/4-5-preview/image-to-video/create-image-to-video.md#1) | 官方接口文档 | 首帧/首尾帧与多图参考互斥；不能混用 |
| [Seedance 2.0 官方发布](https://seed.bytedance.com/blog/seedance-2-0-official-launch) | 官方文档 | 多图参考与 @图片语法；素材上限 |
| [layer-video-continuity](https://skills.sh/layerai/skills/layer-video-continuity) | 公开 Skill | 上一镜尾帧接下一镜首帧；连续性靠帧文件而非纯文字 |
| [Seedance 2.0 上限与首尾帧整理](https://github.com/zenstory-ai/drama-skills/commit/e256a8abc64fe53001a265f444eecde13d1d6f88) | MIT 仓库提交 | 首帧/参考模式互斥、提示词长度建议、参考图取舍 |

## v1.4 外部资料（2026-12-30）

| 来源 | 许可/性质 | 参考点 |
|---|---|---|
| [OpenAI Sora 2 Prompting Guide](https://developers.openai.com/cookbook/examples/sora/sora2_prompting_guide.md) | 官方文档 | 把提示词当成给从未看过分镜的摄影指导的简报；API 参数与文字分工；多镜头块；镜头、动作节拍、光与最终画面 |
| [Google Cloud Veo Prompting Guide](https://docs.cloud.google.com/gemini/platform/models/video/video-gen-prompt-guide?hl=en) / [Veo 3.1 guide](https://cloud.google.com/blog/products/ai-machine-learning/ultimate-prompting-guide-for-veo-3-1) | 官方文档 | 摄影 + 主体 + 动作 + 环境 + 风格与氛围的五段公式 |
| [Seedance 2.0 Prompt Guide](https://docs.byteplus.com/en/docs/modelark/seedance-2-0-prompt-guide) | 官方文档 | 空间层/时间层；主体、动作、场景、光色、运镜、风格、约束；参考素材 |
| [Kling 4.0 User Guide](https://kling.ai/ja/quickstart/kling-4-model-user-guide) | 官方文档 | 素材角色、整体设定、逐场景时间轴、音频；LOCATION MAP / 首帧空间阻塞 / 光学 / 摄影机 / 动作时间示例 |
| [`smixs/visual-skills@video`](https://github.com/smixs/visual-skills) | CC-BY-4.0 · 作者 Serge Shima · 2.2K installs | 多段提示词每段重复完整身份/连续性块；视频模型没有跨生成记忆；连续性清单；提示词骨架与压缩顺序 |

`find-skills` 搜索中另有若干视频提示词技能被 skills.sh/Snyk 标为 critical security audit；本版**没有安装或执行**它们。

## v1.5 时长资料（2026-12-30）

| 来源 | 参考点 |
|---|---|
| [Sora 2 Prompting Guide](https://developers.openai.com/cookbook/examples/sora/sora2_prompting_guide.md) | API 秒数 `4/8/12/16/20`（默认4）；多镜头块可选；较短片段更可靠；没有 4+4+4+3 要求 |
| [Veo 3.1 capability docs](https://docs.cloud.google.com/gemini/platform/models/veo/3-1-generate?hl=zh-TW) | 单次 4/6/8 秒，参考图/高分辨率有额外限制；支持延展 |
| [Kling 4.0 guide](https://kling.ai/quickstart/kling-4-model-user-guide?lang=en) / [Kling capability map](https://klingai.com/document-api/guides/capability-map/video.md) | Kling 4.0 原生 3–30 秒、多关键帧/多镜头能力 |
| [Seedance 2.5 announcement](https://seed.bytedance.com/en/blog/one-take-creation-flexible-referencing-introducing-seedance-2-5) | 单次最长 30 秒、支持续接 |
| [`smixs/visual-skills@video`](https://github.com/smixs/visual-skills) | 区分创作时长与模型单次时长；短片/长片工作流；不强制固定4秒切分 |

## v1.6 音色资料（本机）

- 音色元数据来自本机 `kokoro-voice-library`：Kokoro-82M-v1.1-zh 103 个合成音色（Apache-2.0，见 `https://huggingface.co/hexgrad/Kokoro-82M-v1.1-zh`），以及用户提供的 294 个通用类型/年龄/情绪/角色/方言/解说音色。
- 用户提供音色在 `voice-index.csv` 中标记为 `user-provided (no license metadata)`；音色匹配规则是本技能新增的工作流，不是对这些素材的许可声明。
- 选角原则：先按原文确定人物声音画像和整体基础音色，再按状态/环境查表覆盖；环境音效与换音色文件分开，电话/水下/广播等默认加效果不换人声。

## v1.7 单图故事板首帧资料（2026-12-30）

- 抖音 **AI Token**《可灵4.5只有首尾帧？我把48张分镜塞进 一张图！》：<https://v.douyin.com/AYO2Io6eLIc/>。视频实测把 48 个连续分镜排成 6 列 × 8 行无字故事板，作为一张首帧输入，提示词规定读取顺序、左上首帧/右下尾帧和禁止拼图；记录 5 点：画幅跟随故事板、读取规则/画面约束、高清/少分镜、480P 样片、首尾帧与文生视频及 480P 放大 2K/直出 1080P 对比。
- Kling 4.5 Preview 文档（能力会随版本/账号变化）：<https://kling.ai/document-api/api/video/4-5-preview/image-to-video/create-image-to-video.md>。首尾帧支持首帧或首帧+尾帧；多图参考为 1–9 张图，不能和首尾帧混合。当前入口已有可用多图参考时，优先正规多图路线。
- 本技能把它整理成“仅首尾帧模型”的可选 workaround，不声称是 Kling 官方故事板功能；48 镜是极限压测，实测作者也说“少一些分镜更好”。











## v2.4.3 纠正：用户问的是大段总数（2026-12-31）

- 用户明确：大段内部分不分镜、数量由模型按剧情决定（可一镜到底）；用户要决定的是“全部剧情解析成多少大段”。
- v2.4.3 移除用户指定段内分镜数；开工前只问全片大段总数和段长；用户不回答才由AI按剧情/段长决定大段总数。
- 检查：`check_segments.py --segments N`；旧 `--shots-*` 参数移除。

## v2.4.2 分镜数询问修复（2026-12-31）

- 用户反馈：v2.4.1 测试时分镜数量没有询问；需求是**先让用户决定，用户不回答才由 AI 根据剧情决定**。
- v2.4.2 开工前确认同时询问大段时长和分镜数；用户不回答/按默认才按15秒、分镜数按剧情；只问一次。

## v2.4.1 询问修复与分镜数（2026-12-31）

- 用户反馈：v2.4.0 测试时没有询问；原因是当时按“未指定默认15秒”实现为不追问。v2.4.1 改为开工前询问一次大段时长，分镜数不询问。
- 用户需求补充：分镜数未指定时由我根据剧情自动确定；用户指定时按每段/最低/最高/总分镜N执行。
- 检查：`check_segments.py --shots-per-segment/--min-shots/--max-shots/--total-shots`；一镜到底=1个分镜。（v2.4.3 已移除，改为 `--segments N`）

## v2.4.0 用户指定段长（2026-12-31）

- 用户需求：没有指定时默认约15秒；用户可指定固定生成多少秒、最高多少、最低多少，或一直是多少。
- 规则：固定/最低/最高是硬约束；约/目标是非硬性目标；补上模型上限冲突与不静默改的处理。
- 检查：`check_segments.py --fixed-seconds/--min-seconds/--max-seconds/--target-seconds`。

## v2.3.1 按用户测试修正（2026-12-31）

- 用户明确要求：人物图片 prompt 自带多角度、道具图片多角度、场景不需要多角度；视频 prompt 里出现的人物/场景/道具必须有对应参考图，并明确用户应上传哪张图。
- 人物默认多角度：四视图（头部+正面+侧面+背面；三视图可选）作为主参考，单图仅模型限制备用。
- 场景默认单图：删除五视角/场景排版默认生成；换朝向在视频 prompt 里写机位/朝向/陈设顺序。
- 道具默认多角度：正面/3/4/侧面/背面。
- 参考图槽位改为人物 `-SHEET/-FRONT`、场景 `-MAIN`、道具 `-SHEET/-MAIN`；所有槽位给 `refs/<槽位>.png` 应上传文件。
- 视频大段使用 `出镜实体与参考图` 表（图号/槽位/类型/实体/应上传文件/继承/忽略）；`check_segments.py` 新增校验。

## v2.3 图片提示词、角色设定板和参考图一致性资料（2026-12-31）

- 用户附件《deep场景，人物提取.txt》：9维外貌、皮肤质感、阶段拆分、四视图、五视角、场景排版、防留白；本技能纠正其“设定板提示词不重述人物/场景全描述”的问题。
- 用户附件《三视图_(2).txt》《三视图3D漫专用提示词.txt》：三视图+头部/细节设定板、无文字/水印、统一光线/比例；本技能要求把完整人物描述写进每条提示词。
- 用户附件《道具+角色+场景提取.txt》：纯白背景、正面全身、场景无人、道具/角色/场景结构；补入固定识别段和参考图槽位。
- 用户附件《3D真人提示词.txt》：写实/3D/古风风格词，作为项目视觉锁的词库；单靠风格词不足以保证人物一致。
- 用户附件《30s国漫特效打斗.md》：人物参考图锁定（墨渊/血煞对应图片1/图片2）示例。
- [short-drama-image-prompts](https://github.com/zenstory-ai/drama-skills)（MIT，约6K installs）：图像 prompt 通用顺序、角色/场景/道具板式、字迹/无标签、参考图控制边界。
- [character-design-reference-sheet](https://skills.sh/spirit-sh/superpowers/character-design-reference-sheet)（19.4K installs）：50+词描述锚点、同一段逐字复用、精确年龄/眼睛颜色/hex、参考图板式。
- [character-turnaround-sheet](https://skills.sh/mengto/skills/character-turnaround-sheet)（393 installs）：每个设计细节逐字保留、A姿/同尺度/同底线、四视图无文字。
- [character-consistency](https://skills.sh/svenkatreddy/universal-video-skills/character-consistency)（233 installs）：资产 ID、固定参考卡、不可变特征、参考图与文字分工。
- [layer-environments](https://skills.sh/layerai/skills/layer-environments)（3.6K installs）：环境设定图的机位高度、景深和清场。

## v2.2 源文改编、打斗与动漫动作资料（2026-12-31）

- 用户附件《AI剧本生成.txt》：参考其“画面描述具体、人物表情/动作/场景环境清楚、聚焦可视化”的方向；**不采用**30秒固定、强制钩子、改台词、添加未授权内容。
- 用户附件《小说转剧本.txt》：参考其“画面感、保留关键对话/情绪点”的方向；**不采用**强制第一人称、删除/精简、加钩子、改剧情和台词。
- [screenwriting-skills — sw-format-adaptation](https://github.com/jtydhr88/screenwriting-skills)（632 installs）：场号制/中文剧本格式、场景/动作/对白、改编格式意识；本技能先写场次，镜头/景别/运镜留到分镜。
- [SkillHub — 打斗设计器 · 打击感强化](https://skillhub.cn/skills/user_39a31077/fight-designer)：A/B 风格档、一个一拍公式、三笔账、运镜跟力、实体锁、尺度阶梯、景别槽位、蓄势/爆发/余波三层特效；与用户分享的抖音打斗 skill 同类。
- [优设 — 动作导演 Skill](https://www.uisdc.com/skill-13)：15秒实例、5个因果交锋、17个微动作、实时速度与镜头；阿真Irene。
- [action-director](https://skillhub.cstcloud.cn/skills/6b18ade8c6cd4eb9b0d95997)：15秒4–5个动作区间、顿帧/环境震颤/粒子喷溅、非对称运镜；作为时间轴对照。
- [anime-action-sakuga](https://github.com/liangdabiao/anime-action-sakuga)：2D/3D 动作流派、帧率、冲击帧、涂抹帧、速度线、色彩铁律、15–45秒动作系统；只吸收通用规则，不复制其作品角色/镜头/台词。
- [为什么你的 AI 打戏没有爽感？99% 的人都缺了这 1 帧](http://mp.weixin.qq.com/s?__biz=MzkzMzk5MDE3Mg==&mid=2247485054&idx=1&sn=8a4c866af36aee4fe2afb7e1e90de19c)：打击帧、施力/受力清晰度对比、画面抖动、闪屏/音效辅助。
- 动漫桥段分析：[TechStorm《Why the Naruto and Sasuke Clash Still Defines Modern Anime》](https://techstorm.tv/why-the-naruto-and-sasuke-clash-still-defines-modern-anime-qu4)、[ScreenRant《10 Best Anime Fights…》](https://screenrant.com/best-anime-fights-with-god-tier-animation/)、[GameRant《Why Yuji vs Choso is Such a Brilliant Fight》](https://gamerant.com/jujutsu-kaisen-yuji-vs-choso-brilliant-fight/)；只作为打斗技法参考，提示词不写作品/角色名。

## v2.1 台词/内心/口型与音色试听资料（2026-12-30）

- [Script Magazine — Off Screen and Voice Over](https://scriptmag.com/features/ask-dr-format-off-screen-voice-over-everything-you-want-to-know)：O.S.（同场画外，角色在场景里但不在镜头中）与 V.O.（叙述/内心等不在场景声音层）的区别；能否被同场人物听到是关键。
- [director-3d-for-agent — Video Prompt Anatomy, Lip-Sync & Sound Design](https://github.com/0xAstroAlpha/director-3d-for-agent/blob/main/guides/05_prompt_anatomy_and_audio.md)：台词嵌进时间/动作、口型锁；画外音/内心独白要显式写进声音声明，否则模型会漏；无台词时锁闭唇；用可见微动作写情绪，避免堆形容词。
- [short-drama-video-prompts 的 performance-action-timing](https://github.com/zenstory-ai/drama-skills)：VO/OS 发声窗口、气口、台词装不下时的处理、声音与口型分流；本技能吸收其“台词必须有发声窗口”的检查。
- 用户反馈（2026-12-30）：用户直接把视频提示词交给视频模型，模型不懂音色库 ID/音频文件；音色音频只供用户在音频库中试听“是否符合”，以及后期 TTS/配音参考。

## v2.0 大段/镜头分层资料（2026-12-30）

- 用户提供的 13 秒课程片段（AI漫剧制作全流程：有分镜和无分镜的区别）：明确“镜头的运动叫运镜，镜头场景的切换叫分镜”。这支持把镜头内运镜与大段内的切镜分开，不把运镜当新分镜。
- [novel-storyboard](https://github.com/yzsp-studio/novel-storyboard)（MIT）：三层结构“段（一次视频生成，≤15秒）→ 分镜（段内剪切）→ 分镜图”；先按剧情单元分段、再在段内切镜的流程；本技能的默认大段/段内分镜正是按这个概念重写。
- [short-drama-video-prompts](https://github.com/zenstory-ai/drama-skills)（MIT，约 6.2K installs）：多镜合生 `GROUP-...`，成员同场紧邻、组时长等于成员之和、覆盖不重不漏；本技能把“一段多镜”设为默认而不是可选加项。
- [short-drama-storyboard](https://github.com/yi1108/printfilm)（GitHub源码）：默认少分镜长片段，优先每段 12–15 秒，段内可有内部景别变化，不把每个微动作/每句台词拆成独立节点——与用户反馈一致。
- [seedance-storyboard-skill](https://cdn.jsdelivr.net/gh/Supreme-Ultimate/novel-to-script-team@HEAD/skills/seedance-storyboard-skill/SKILL.md)：15 秒拆解原则、每个剧情点一条提示词、段内可含多组镜头。
- [Wan 3.0 视频生成 Prompt 指南](https://www.alibabacloud.com/help/zh/model-studio/wan3-video-generation-prompt-guide)（官方）：多镜头用时间戳分段；本技能不固定每镜头 2–5 秒，只把切点绑到剧情/信息变化。

## v1.2 案例来源

用户提供的 30 秒 AI 视频《禁咒》与同名提示词文档（2026-12-29）。v1.2 通过抽帧、逐镜中点对照和场景切点检测，反向总结了 3–4 秒特效镜、关键动作可见性、全局锁/镜头矛盾、模型参数分离、精确切点和音频策略等规则。案例的具体素材没有复制进本仓库；可复用的规则见 `vfx-shortform.md`。

## v1.3 案例来源

用户提供的寓言《吃鱼与捕鼠的猫儿们》（2026-12-29，原文约一千余字）。v1.3 用它测试了长旁白、多次时间跳跃、族群分化、建筑演进、群声、三个“或许”结尾和道德收束；发现旧版缺少寓言/旁白/群像/多结局规则，因此新增 `fable-allegory.md`。该试跑不是第三方技能来源；故事原文没有复制进技能仓库。

## 许可证提示

- `short-drama-storyboard`、`cinematography`、`prompt-engineering-patterns` 均为 MIT。
- `film-storyboard-skill` 为 GPL-3.0；本技能只吸收通用电影原则，没有复制其文件、长段文字或代码。若要直接复用其内容或代码，应重新评估许可证。
- `smixs/visual-skills@video` 为 CC-BY-4.0；本技能引用的是通用提示词原则，并在此注明作者和许可证。若直接复用其正文/代码，需保留署名和许可证。
- 第三方技能的安装、更新、复制仍应由用户明确确认；本技能只把公开方法用于改进自己的规则。

## v1.4 变化

- 新增 `prompt-contract.md`：盲画家测试、每条模型提示词的自足内容、多段重复完整连续性块、参考图角色、轴线/站位/特效内联、时间码与 API 参数分工。
- 强调“策划字段不能替代视频提示词”：角色标签、衔接指令、首帧/尾帧和场景必须重新写进模型 prompt。
- 多段生成默认每段重复完整身份/服装/场景/光/机位/人物位置/上一镜尾帧；不允许以“同上、接上镜”省略。
- 提示词中加入参考图/参考视频逐张用途、要保留/忽略的属性；无参考图则重复文字识别词。
- 视频提示词的盲画家检查与检查器新选项 `--require-self-contained`。

## v1.5 变化

- **取消强制 4+4+4+3**：模型文档没有要求每 15 秒四等分；此前的 `0-4/4-8/8-12/12-15` 是旧模板格式约定。
- 新增 `timing-and-rhythm.md`：剪辑镜/生成段分层；模型时长对照；默认一个生成段一个连续镜头；转场按内容而非计时器。
- 默认不再 15秒/12镜；时长、镜数、时间标签由内容与模型决定。15秒四段、3–4秒特效镜成为可选预设。
- 分镜检查器不再要求 15 秒四段；支持任意时长和可选时间区间，只检查区间有效性。
- 新增 `tests/smoke_variable_duration.md`；新增 `templates/可变时长镜头卡.md`；旧模板和特效模板标注为可选预设。
- 从“每个 4 秒一个动作”改为“动作占够时间”；多镜头只作为模型能力匹配的选项，不是默认。





## v2.3 变化

- 新增图片提示词合同：固定识别段、主参考图+设定板、无字/无人/无标签、稳定 REF 槽位。
- 参考图不能代替文字；视频段用 `出镜实体与参考图` 表/`【参考图】`，`【全局】`仍粘贴固定识别段。
- `check_segments.py` 要求出镜实体与参考图表和【参考图】，并检查槽位/应上传文件/图号是否进入 prompt。

## v2.2 变化

- 新增源文锁定/专业剧情改编：不改主体事件、顺序、结局、能力/胜负、人物关系、视角；不新增/改/删台词；不采用参考文档冲突规则。
- 新增小说/作文/纯画面/打斗输入模式；纯画面和打斗可扩写动作、镜头、特效，但不凭空加剧情/角色/背景/台词；打斗局部分胜负可设计。
- 新增打斗 A/B、2D/3D/真人、拍公式、三笔账、运镜跟力、实体锁、尺度阶梯、冲击帧、三层特效、多人控制；新增 `check_source_lock.py`。

## v2.1 变化

- 新增 `references/dialogue-performance.md`、`templates/台词与表演表.md`：先分类台词/画外同场/内心独白/旁白/电话/群声/无台词，再写目标—障碍—策略—潜台词和可听可见表演。
- 大段卡和视频提示词不再写 `大段音色`、`音色：`、voice_id、音频路径或参考音频；只写台词文本、类型、说话人/听者、口型、情绪/表演。
- `_人物音色分配.txt` 改为用户试听/后期参考，增加试听句、段内覆盖记录，明确不是视频模型输入。
- 检查器 `check_segments.py` 取消 `--require-voices`，改为检查：每段一条 `【台词与表演】`、无音色 ID/路径、时间轨等。
- 更新 `SKILL.md`、`voice-casting.md`、`storyboard-format.md`、`checklist.md`、`prompt-contract.md`、`timing-and-rhythm.md`、`storyboard-sheet.md`、`fable-allegory.md` 与相关模板。

## v2.0 变化

- 默认改为“先分约15秒生成大段 → 再在段内切分镜 → 每段一条多镜视频提示词”。
- 大段可一镜到底，也可有多个分镜；不再默认一个生成段一个连续镜头，不强制每段多镜，不按 4+4+4+3 或 4 秒网格切。
- 澄清“运镜不是分镜”；只在场景/空间/时间/机位/视点主体变化时新增分镜。
- 模型不支持多镜时先说明并让用户选择，不静默改成逐镜生成。
- 新增 `scripts/check_segments.py`、`templates/生成大段卡.md`、`templates/分段总表.md`、`tests/smoke_segments.md`；更新 SKILL、格式、生成方案、检查清单、音色/故事板文档。

## v1.7 变化

- 新增 `references/storyboard-sheet.md`：仅首尾帧模型的单图故事板首帧模式。
- 新增 `scripts/build_storyboard_sheet.py`：C×R 拼接无字故事板、顺序清单、画幅/分辨率控制。
- 新增 `templates/故事板拼图首帧卡.md`，记录 48 镜/45 秒实测、5 点经验、提示词与限制。
- `SKILL.md` 新增可选路线；`ai-generation.md` 增加C 单图故事板 和 Kling 能力差异提示。
- 注意：这是实测 workaround；当前 Kling 4.5 已有可用多图参考时优先用正规多图路线。

## v1.3 变化

- 新增 `fable-allegory.md`：寓言/讽喻、长旁白、群声、族群卡、共享地图与时代演进、多结局分支、文内文字、叙事优先资产档。
- 新增 `templates/寓言镜头卡.md`。
- 明确 18 镜上限可用于中长篇寓言；旁白按 4–5 字/秒估容量，不用超长旁白硬塞 12 镜。
- 旁白（画外）、群声（画外）不要求逐只口型；群体用 faction 群像卡，个体只在有特写/台词/关键选择时建完整卡。
- 场景允许多个建筑/权力阶段共享一张地图，不每阶段重画世界；多结局按并列假设写，不演成连续事件。
- 默认寓言画风改为风格化动画/绘本，而非真人写实。
- 文内文字只留短标题/徽记，完整名称由旁白承担。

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
- 与旧版完整兼容：12 镜 × 15 秒、四段时间轴、角色标签、轴线、首尾帧、接缝表的原有约束继续有效（v1.5 起这些改为可选预设，不是默认）。

## 官方参考图/视频能力来源（2026-12/2027-01 核验）

- 万相 3.0 视频生成 Prompt 指南（参考生视频、图N/视频N/音频N、参考图编号）：https://help.aliyun.com/zh/model-studio/wan3-video-generation-prompt-guide
- Seedance 2.5 提示词指南（30 秒、30 图/10 视频/10 音频、1–5 主体多视图建议、多视角拆分建议、首尾帧/关键帧）：https://docs.volcengine.com/docs/ark/seedance-2-5-prompt-guide
- Kling 4.5 Preview Image-to-Video API（1–9 多图参考；首尾帧与多图参考互斥；多图参考开头可能闪参考拼版）：https://kling.ai/document-api/api/video/4-5-preview/image-to-video
- Kling 视频能力地图（4.5 Preview 45s、4.0/4.0 Flash 能力对比）：https://klingai.com/document-api/guides/capability-map/video
- Seedance 2.0/2.5 多视图实践说明（2.0 多视图易认成多人，2.5 1–5主体可多视图）：腾讯云开发者社区文章《ai真人短剧怎么制作？定妆资产规范表、主体定义模板与判废表（2026）》：https://cloud.tencent.com.cn/developer/article/2755047

## 官方声音/运动/模型能力来源（2026-12/2027-01 核验）

- 万相3.0-视频生成能力页（30秒、30fps、原生台词/BGM/音效、最多20多模态、音频参考5段/总15秒）：https://help.aliyun.com/zh/model-studio/wan3-video-generation-guide
- Kling 4.5 Preview 官方博客（原生对白/音乐/音效、多语言口型）：https://kling.ai/blog/kling45preview-is-now-live-subscribers-get-early-access
- Kling 4.5 Preview Image-to-Video API（1–9多图参考、首尾帧互斥、480p草稿）：https://kling.ai/document-api/api/video/4-5-preview/image-to-video
- Kling 能力地图（4.5 Preview 45s/音画/480p样片）：https://klingai.com/document-api/guides/capability-map/video
- Seedance 2.5 官方提示词指南（30秒、30图/10视频/10音频、运动/白模/线稿、多视角拆分）：https://docs.volcengine.com/docs/ark/seedance-2-5-prompt-guide
- Seedance 2.5 参数实践（seed 可选，渠道不保证一致）：https://github.com/yir-ai/docs/blob/a1658a4ea73270ac8abe0390dd94d13aafafb597/docs/zh/models/bytedance/seedance-2-5.mdx

## 官方多镜头能力来源（v7核验）

- Seedance 2.0 官方发布：支持15秒高质量多镜头音视频输出、9图/3视频/3音频、原生音频：https://seed.bytedance.com/zh/blog/seedance-2-0-%E6%AD%A3%E5%BC%8F%E5%8F%91%E5%B8%83
- Kling 能力地图（4.0 Flash 单/多镜头；4.5 Preview多镜头）：https://klingai.com/document-api/guides/capability-map/video
- Wan 3.0 能力/提示词指南（30秒多镜头、每镜4–6秒）：https://help.aliyun.com/zh/model-studio/wan3-video-generation-guide
