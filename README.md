# ai-skill-

个人 DSH 技能集合。

## skills/plot-to-ai-storyboard

把剧情或剧本转成可直接做 AI 画面的生产稿：

- 提取人物、场景、道具的可生图设定：人物九维外貌、四视图、场景共享空间与五视角、道具六维描述。
- 生成 15 秒分镜：角色标签映射、台词口型、机位、音效、四段时间轴。
- 补齐轴线、站位、首帧/尾帧和接缝检查，避免 AI 分镜合并后越轴、换边或状态穿帮。
- 适配图生视频/文生视频：角色与场景参考图、首尾帧、4 秒微镜拆分、合并顺序。

主说明见 [skills/plot-to-ai-storyboard/SKILL.md](skills/plot-to-ai-storyboard/SKILL.md)。

### 安装

把 `skills/plot-to-ai-storyboard/` 复制到：

```text
$DSH_HOME/skills/plot-to-ai-storyboard/
```

重启或刷新技能列表后即可在对话中使用 `plot-to-ai-storyboard`。

### 快速调用

```text
用 plot-to-ai-storyboard 处理下面这段剧情。
画幅 16:9，每镜 15 秒，先做 12 镜精简版，写实电影感，无字幕、无背景音乐。
先提取人物、场景、道具的可生图设定，再出分镜和站位衔接方案。
最后给出无穿帮的完整视频提示词。
```
