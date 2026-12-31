# ai-cartoon-skill

动画/漫画分镜与提示词技能集合。

## skills/plot-to-ai-storyboard

当前版本 **v2.6.0**。历史版本见 [CHANGELOG.md](CHANGELOG.md)，可用 Git tag `v1.0.0`、`v1.1.0`、`v1.2.0`、`v1.3.0`、`v1.4.0`、`v1.5.0`、`v1.6.0`、`v1.7.0`、`v2.0.0`、`v2.1.0`、`v2.2.0`、`v2.3.0`、`v2.3.1`、`v2.3.2`、`v2.3.3`、`v2.4.0`、`v2.4.1`、`v2.4.2`、`v2.4.3`、`v2.5.0`、`v2.5.1`、`v2.6.0` 回退。

把剧情或剧本转成可直接做 AI 画面的生产稿：

- **v2.6.0 强/弱模型分流（开工前先问）**：强/多镜模型（Seedance 2.5 满血、Kling 4.5、Kling 4.0 等）走15秒大段一条多镜提示词，按剧情拍点，不默认首尾帧；弱/轻量模型（Seedance 2.0 Fast、Seedance 2.0、Kling 4.0 Flash 等）走镜头首尾帧链。两路线都必须先剧情节拍、写清站位/走位、打斗节拍、特效、镜头和剪辑接点；长视频/高频切镜按镜头+剪辑，不按1秒一条生成。新增 `model-profiles.md`、`long-form-editing.md`。
- **v2.6.0 关键帧不是全员合影（弱路线）**：每镜登记本镜出镜/画外/禁现；未出镜资产保留，后续回原槽位生成新关键帧。
- 提取人物、场景、道具的可生图设定：人物九维外貌与多角度主图、场景共享空间单图、道具六维与多角度主图。
- 小说/作文改编（v2.2）：先锁源文事件、顺序、结局、人物关系、能力/胜负和逐字台词，再写专业剧情；只增加环境/动作/表情/声音等视觉细节。**不新增/改/删台词，不强制第一人称、删减、加钩子或 30 秒；不加原文没有的事件/角色/能力。**
- 纯画面/打斗扩写（v2.2）：A 写实打击感 / B 玄幻动漫炫酷、2D手绘/3D/真人；打斗节拍、三笔账、运镜跟力、实体锁、尺度阶梯、冲击帧、蓄势-爆发-余波特效、多人控制；只学动漫高级打斗的技法，不照搬角色/画面/台词。
- 图片提示词/参考图（v2.3.1）：人物默认多角度主图、场景只单图、道具默认多角度主图；每条图片 prompt 必须自含完整重要描述和 `固定识别段`，不能只写“将上述人物做四视图”；稳定 `REF-...` 槽位和 `refs/<槽位>.png` 应上传文件；视频段用 `出镜实体与参考图` 表+`【参考图】`，所有出镜人物/场景/道具逐个列出，仍复述固定识别段。
- 画像辅助法（v2.3.2）：**文字分区/文字路线**，不是实际在场景图上画线或生成带框图；用 `F1/F2…` 描述站位、镜头框、人物起点/终点/路线；段内切镜上尾=下头；段间/跨场景锁框；每个视频 prompt 有 `【场景站位】`。
- 用户段长控制（v2.4.0）：默认约15秒；用户可指定固定/最低/最高/范围/目标；裸“每段N秒”按固定；“一直/全部”固定；未指定时开工前先问一次，不指定/按默认再按15秒；模型上限冲突先说明。
- 用户大段总数控制（v2.4.3）：开工前问全片分成多少大段；用户不回答/按默认才由AI按剧情/对白动作/段长决定；**段内是否分镜、分几个由模型按剧情决定，不问用户**。
- 分层分镜：B 默认先按剧情分约15秒大段，段内拆4–8秒真实镜头，每镜首尾帧单独生成；不强制 4+4+4+3、不用 4 秒网格。A legacy 才是一段一条多镜一次生成。
- 强化镜头设计：景别/角度/机位高度/焦段/运镜、起点→核心动作→终点、对白切法与接招反应、群戏纵深调度、转场语法。
- 补齐轴线、站位、段首/段尾和接缝检查，避免 AI 分镜合并后越轴、换边或状态穿帮。
- 首帧/尾帧只画起点/终点，不提前画结果；场景默认单图，换朝向用 prompt 的机位/朝向/陈设顺序表达。
- 支持可选的 3–4 秒特效/动作短片模式：30 秒案例反推、全局锁、特效主体优先、关键动作可见性、模型参数分离和精确切点后剪。
- 支持寓言/旁白模式：长旁白、群声、族群卡、建筑时代演进、共享地图、三个并列结尾、道德收束与叙事优先资产档。
- 视频提示词自足化：轴线、机位侧、人物站位/朝向/视线、道具状态、上一段尾帧、特效方向、光线、台词类型与口型都写进 prompt；角色表/轴线表只是策划，不能替代模型输入。
- 台词/内心独白层（v2.1）：先分画内台词、画外同场（O.S.）、画外音（内心）、旁白、电话/群声、无台词；写说话人/对者/谁动口/目标—障碍—策略—潜台词/可听可见表演；无台词锁闭唇；不编台词、不改台词。
- 源文保真检查（v2.2）：`check_source_lock.py` 对照原文与专业剧情的引号文本，列出可能漏台词/新增台词的候选；只给人工复核，不冒充主体情节保真证明。
- 人物音色试听层：按剧情/性格/年龄/关系从 397 声线索引选整体基础音色；`_人物音色分配.txt` 里保留 `voice_id`/路径/试听句/段内覆盖，供用户试听与后期；**视频提示词不写音色 ID/音频路径**，不要把音频塞给看不懂的视频模型。
- 单图故事板首帧模式（仅首尾帧模型）：6×8=48 镜的无字故事板作为一张首帧，提示词控制读取顺序、首尾分镜和禁止拼图/静态平移；先 480P 后 1080P。
- 适配图生视频/文生视频：角色与场景参考图、段首尾帧、按模型单次上限调整大段长度、合并顺序；不固定 4 秒一段。

主说明见 [skills/plot-to-ai-storyboard/SKILL.md](skills/plot-to-ai-storyboard/SKILL.md)。

方法来源与许可证说明见 [skills/plot-to-ai-storyboard/references/sources.md](skills/plot-to-ai-storyboard/references/sources.md)。这些外部项目只作为方法论参考，没有安装到你的技能目录。

v1.2 的 30 秒特效案例规则见 [skills/plot-to-ai-storyboard/references/vfx-shortform.md](skills/plot-to-ai-storyboard/references/vfx-shortform.md)。

v1.3 的寓言/旁白规则见 [skills/plot-to-ai-storyboard/references/fable-allegory.md](skills/plot-to-ai-storyboard/references/fable-allegory.md)。

v1.4 的提示词自足契约见 [skills/plot-to-ai-storyboard/references/prompt-contract.md](skills/plot-to-ai-storyboard/references/prompt-contract.md)。

v1.5 的时长与节奏规则见 [skills/plot-to-ai-storyboard/references/timing-and-rhythm.md](skills/plot-to-ai-storyboard/references/timing-and-rhythm.md)：视频模型只规定单次时长档位，不要求 15 秒四等分。

v1.6 的音色锁定、镜头覆盖和音色库规则见 [references/voice-casting.md](skills/plot-to-ai-storyboard/references/voice-casting.md) 与 [references/voice-library/](skills/plot-to-ai-storyboard/references/voice-library/)。

v1.7 的单图故事板首帧模式见 [references/storyboard-sheet.md](skills/plot-to-ai-storyboard/references/storyboard-sheet.md)；模型已支持多图参考时优先正规多图流程。

v2.0 的“大段→段内分镜→每段一条多镜提示词”规则见 [references/timing-and-rhythm.md](skills/plot-to-ai-storyboard/references/timing-and-rhythm.md) 与 [references/storyboard-format.md](skills/plot-to-ai-storyboard/references/storyboard-format.md)。

v2.1 的“台词/内心独白/旁白分类 + 音色只做试听参考”规则见 [references/dialogue-performance.md](skills/plot-to-ai-storyboard/references/dialogue-performance.md) 与 [templates/台词与表演表.md](skills/plot-to-ai-storyboard/templates/台词与表演表.md)。

v2.2 的小说/作文源文锁定见 [references/source-adaptation.md](skills/plot-to-ai-storyboard/references/source-adaptation.md) 与 [templates/专业剧情.md](skills/plot-to-ai-storyboard/templates/专业剧情.md)；打斗/动作/特效见 [references/fight-action-vfx.md](skills/plot-to-ai-storyboard/references/fight-action-vfx.md) 与 [templates/打斗大段卡.md](skills/plot-to-ai-storyboard/templates/打斗大段卡.md)。

v2.4.0 的图片提示词/参考图与站位契约见 [references/image-prompt-contract.md](skills/plot-to-ai-storyboard/references/image-prompt-contract.md)、[references/entity-extraction.md](skills/plot-to-ai-storyboard/references/entity-extraction.md) 与 [templates/entity-card.md](skills/plot-to-ai-storyboard/templates/entity-card.md)；画像辅助法见 [references/blocking-map.md](skills/plot-to-ai-storyboard/references/blocking-map.md) 与 [templates/站位与衔接方案.md](skills/plot-to-ai-storyboard/templates/站位与衔接方案.md)。

v2.5.0 的 B 镜头首尾帧链见 [references/shot-chain.md](skills/plot-to-ai-storyboard/references/shot-chain.md)、[templates/镜头链大段卡.md](skills/plot-to-ai-storyboard/templates/镜头链大段卡.md) 与 [scripts/check_shot_chain.py](skills/plot-to-ai-storyboard/scripts/check_shot_chain.py)；旧 A（每段一条多镜一次生成）保留为 legacy。


v2.6.0 的强/弱模型分流与长视频剪辑见 [references/model-profiles.md](skills/plot-to-ai-storyboard/references/model-profiles.md)、[references/long-form-editing.md](skills/plot-to-ai-storyboard/references/long-form-editing.md)；强路线用 [storyboard-format.md](skills/plot-to-ai-storyboard/references/storyboard-format.md) + `check_segments.py`，弱路线用 [shot-chain.md](skills/plot-to-ai-storyboard/references/shot-chain.md) + `check_shot_chain.py`。
v2.5.1 的关键帧出镜规则：每镜登记本镜出镜/画外/禁现；未出镜的参考物保留在资产库、后续再用，不把全部参考图当合照生成。规则见 [references/shot-chain.md](skills/plot-to-ai-storyboard/references/shot-chain.md) 与 [references/checklist.md](skills/plot-to-ai-storyboard/references/checklist.md)。

### 安装

把 `skills/plot-to-ai-storyboard/` 复制到：

```text
$DSH_HOME/skills/plot-to-ai-storyboard/
```

重启或刷新技能列表后即可在对话中使用 `plot-to-ai-storyboard`。

### 快速调用

```text
用 plot-to-ai-storyboard 处理下面这段剧情。
画幅 16:9；默认按每大段约15秒分段，段内可多镜也可一镜到底；每段一条多镜视频提示词，不按4+4+4+3或4秒网格切。
先判输入：小说/作文先锁事件和原文台词，主体不改、不加台词，转专业剧情；只有纯画面/打斗描述就扩写动作/镜头/特效，不编前因后果。
提取人物、场景、道具；把台词/内心独白/旁白/画外同场/电话/群声分清，写台词与表演表。
按每大段约15秒先分段，再在段内切分镜，每段一条多镜视频提示词；可一镜到底也可多镜。
音色只做用户试听/后期参考，输出人物音色分配表；视频提示词里不要写音色 ID/音频路径，只写台词、情绪、潜台词、表演和口型。
打斗先选 A写实/B玄幻动漫 与 2D/3D/真人；写打斗节拍、三笔账、冲击帧、特效层级、运镜跟力；不新增台词/能力/角色/胜负。
人物/场景/道具图：人物和道具默认多角度主图，场景只单图；所有重要描述写进 prompt；视频里出现的人物/场景/道具都要有 `出镜实体与参考图` 行和应上传文件。
最后给出无穿帮的完整视频提示词。
```
