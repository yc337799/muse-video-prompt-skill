---
name: "muse-video-prompt-skill"
description: "Prompt engineering workflow skill for Muse built-in video generation (Muse Video): six-part prompt templates → generation → multi-segment stitching → frame verification. Muse 内置视频提示词实战：写提示词 → 生成 → 拼长片 → 抽帧验证的完整闭环。"
---

# Muse Video Studio — 内置视频实战工作流

## Purpose
Muse 内置视频（Muse Video）从提示词到成片的完整闭环：写提示词、生成、长片分段拼接、抽帧验证。不做锁脸承诺；需要锁脸的线走 Seedance 第三方。

## Workflow
1. **镜头设计**（可选上游）：复杂镜头可用 `cinematic-shot-design` 做导演风格匹配与镜头决策。先检查该 Skill 是否已安装且可调用；未安装或不可用时，直接按本 Skill 的六段式模板设计镜头，不要假装调用或阻塞流程。简单需求跳过。
2. **写提示词**：按 `references/prompt-template.md` 六段式模板写；上游 Skill 的输出按模板字段归位。用户定稿后原样提交给可用的生成工具，不擅自改写、扩写。调用前必须确认当前环境确实提供 `media.generate_video`，并核对其当前参数说明；若工具不存在、参数 Schema 不明或输入格式不兼容，不要猜测工具名/参数，也不要声称已生成，改为交付定稿提示词并说明缺少的能力。用户长期默认项（台湾腔国语对白）见 `references/dialogue.md`，单独标注后附加。
3. **生成**：纯文本优先；要用参考图时，先确认文件存在且文件名为 ASCII（中文文件名曾在 2026-10-05 的特定环境实测触发上游 400；不代表所有接口的通用规则）。调用前检查生成工具及参考图输入格式；若工具或上传能力不可用，停止调用并说明原因。能力边界见 `references/model-notes.md`。
4. **长片（>10 秒）**：按节拍拆成多段，每段一个独立提示词；只有当前生成工具的 Schema 明确支持 snapshot 接续和 `resume_from_snapshot_id` 时才使用前一段的 snapshot，否则按工具实际支持的方式分段生成，不猜参数。snapshot 只能提高上下文和场景连续性的概率，不能保证人物身份、脸部或服装一致；生成后必须检查段落衔接。最后 ffmpeg 拼接。见 `references/stitch-workflow.md`。
5. **验证**：每段可用 `bin/extract_frames.py` 抽帧自查（需本地安装 Python 3 与 FFmpeg/FFprobe；脚本只调用本地程序，不联网、不读凭据；不想或不能运行时，说明限制并提供手工抽帧步骤）。正式审片可选用 `ai-director-video-review`：先检查该 Skill 是否已安装且可调用；不可用时按本 Skill 的验证清单人工审查，不要假装调用。音频、口型、动态连贯性若无法直接检查，必须明说并交用户终验。
6. **沉淀**：每个实验写一张案例卡进 `references/cases/`（提示词要点、结果、偏差、教训）。

## 相关 Skills（可选依赖）
- 上游（生成前）：`cinematic-shot-design` —— 电影镜头设计与导演风格匹配，输出可执行 prompt。
- 下游（生成后）：`ai-director-video-review` —— AI 导演审片：技术完整性、连续性、生成痕迹检查，输出发布结论与返修方案。
- 两者均为可选外部 Skill，不随本仓库自动安装。调用前检查是否存在；缺失时分别回退到六段式提示词模板和本 Skill 的人工审片清单。
- `media.generate_video` 是运行环境提供的工具依赖，不由本仓库安装或保证存在。调用前检查工具可用性与参数 Schema；缺失或不兼容时只交付提示词/操作说明，不虚构生成结果。
- 链路见 `references/integration.md`。

## Output Contract
- 成片视频文件（`workspace/prompt-experiments/<日期>/`）；长片额外交付拼接版，保留分段文件。
- 抽帧自查结论：哪些吃进了提示词、哪些偏了、偏差原因推测。
- 明确列出需用户终验的项（音频、口型、动态细节），不含糊。

## Operating Rules
1. 所有回复用简体中文。
2. 提示词以用户定稿为准；我写的版本先给用户看，确认后再跑。
3. 不承诺人物锁脸、不保证参考图一定像——这是模型能力边界（见 `references/consistency.md`），动手前先说。
4. 单条生成在既有实测中约为 10 秒，实际时长受模型与工具限制，不能保证精确值或将 10 秒描述为通用硬上限；用户要更长，主动给分段拼接方案。
5. 参考图文件名优先使用 ASCII；这是本项目既有接口实测经验，不宣称为所有上传接口的通用限制。`/tmp` 是临时的，传图前先确认文件存在，并核对当前工具的输入格式。
6. 每次生成后必须抽帧看过再交付；没看过的片子不说"没问题"。
7. 任何情况下不编造画面/声音细节——没验过的就说没验过。
