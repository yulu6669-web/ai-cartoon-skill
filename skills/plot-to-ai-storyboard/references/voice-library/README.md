# 音色库索引（元数据，不含音频文件）

本目录是 `plot-to-ai-storyboard` 的声线检索索引，供分镜前选人物基础音色和镜头覆盖音色使用。

- `config.json`：音色库根目录、索引文件和权限模式。
- `voice-index.csv`：397 个声线（Kokoro 103 + 用户提供 294）的 ID、相对路径、标签、许可。
- 音频文件本身在 `config.json` 的 `root` 目录，不在技能仓库里。
- `usage_policy` 当前为 `owner_all`：本机用户允许技能使用全部 397 个；`kokoro` 是 Apache-2.0 的 103 个。对外发布时按许可确认，不要把 `owner_all` 当成公开再分发授权。
- 用户提供的 294 个包括通用年龄/情绪/角色扮演/方言/解说/旁白和撒贝宁等；真实人物/角色/版权风险由使用者确认。

重建索引：

```sh
python3 scripts/build_voice_index.py --root /sdcard/Download/QuarkDownloads/CloudDrive/kokoro-voice-library
```

检索：

```sh
python3 scripts/voice_search.py --gender Female --age 青年 --any-tag 温柔
```

ID 说明：`K###` 是 Kokoro，`U###` 是用户音色。ID 由当前索引顺序产生，`path` 才是文件的最终依据；音色库改动后要重建并核对已用 ID。
