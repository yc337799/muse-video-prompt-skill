# Muse Video Prompt Skill

**A battle-tested workflow skill for Muse's built-in video generation (Muse Video): from prompt to final cut.**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) [![GitHub stars](https://img.shields.io/github/stars/masonmosen/muse-video-prompt-skill.svg)](https://github.com/masonmosen/muse-video-prompt-skill/stargazers)

## Demo

> **Text-only demo for now.** At the last documented check (2026-12-01), Muse built-in video generation was blocked upstream by region (403 `video_not_available`). This status may have changed; the demo section therefore uses documented case studies rather than claiming current availability.
>
> - **Hangzhou National Day trip, 30.04s, 9:16** — full-chain case: prompt → multi-segment stitching → frame verification (see `references/cases/`).
> - **Mahjong, 30s** — negative case, kept as a limit: snapshot does not lock faces; the three segments used different people.

## Install

```bash
git clone https://github.com/yc337799/muse-video-prompt-skill.git
# Drop the repository directory into your agent's skills directory, e.g.:
#   Claude Code → ~/.claude/skills/muse-video-prompt-skill/
```

### Local prerequisites

- Python 3 (only needed for the optional frame-extraction helper and its tests).
- FFmpeg and FFprobe available on `PATH` (needed by `bin/extract_frames.py` and the stitching workflow).
- Run the helper tests from the repository root with `python3 -m unittest discover -s tests -v`.
- Video generation itself requires a compatible `media.generate_video` tool supplied by the host environment. This repository does not install that tool, grant access, or define its live parameter schema. Check the actual tool and schema before calling it; if unavailable, use the prompt-writing workflow only and report that generation cannot be run here.
- `cinematic-shot-design` and `ai-director-video-review` are optional external Skills; they are not bundled or installed by cloning this repository. If absent, use the prompt template and manual review checklist in this repository.

[English](#english) | [简体中文](#简体中文-1)

## Security note

This skill ships a helper script, `bin/extract_frames.py` (70 lines), plus seven unit tests in `tests/test_extract_frames.py`. It only calls your local `ffprobe` (to read the video duration) and `ffmpeg` (to extract frames as PNGs). It makes no network requests, downloads nothing, reads no credentials, and writes nothing except the PNG frames you ask for. If your agent asks for confirmation before installing or running it, that is its normal safety check for third-party code — you can safely approve. Prefer not to run scripts? The skill works fine without it: the six-part prompt template and the manual frame checks in `references/` need no scripts at all.

---

## English

The hardest part of AI short video isn't hitting "generate" — it's **writing prompts that land, stitching long videos coherently, and managing character continuity**.
This skill is a production-hardened workflow for Muse's built-in video generation:

- **Six-part prompt template**: duration & aspect / character / setting / timed beats / camera language / audio / dialogue / restrictions — plus POV lifestyle, talking-head, and multi-segment variants
- **Multi-segment stitching**: clips are split by beats and may be chained with snapshot IDs to improve context continuity (not identity or face consistency); compatible segments can be concatenated with FFmpeg stream copy without re-encoding
- **Frame-extraction verification**: auto-extract frames after every generation; what matched the prompt and what drifted, in writing
- **Honesty-first**: face-lock is weak on built-in video, reference likeness isn't guaranteed — limits stated upfront, never oversold
- **Growing case library**: every experiment becomes a case card (prompt points / result / drift / lesson)

### How it differs from `muse-video-skill`

[LuoJiangYong/muse-video-skill](https://github.com/LuoJiangYong/muse-video-skill) (MIT) is an excellent **pre-production engine** (script / storyboard / art direction → compiled downstream model calls); its engineering ideas (thin center + on-demand loading + deterministic scripts) are this skill's architectural blueprint.
This skill is positioned differently: **a hands-on workflow for built-in video** — write the prompt, use a compatible generation tool supplied by the host environment when available, stitch, and verify. Video generation is not bundled with this repository; without the host tool, the prompt-writing and manual review workflows remain usable.

### Layout

```
muse-video-prompt-skill/
├── SKILL.md                  # Entry: workflow + operating rules (Agent Skills format)
├── CONSTITUTION.md           # Design constitution: honesty / final cut / short loop / compound / lean
├── README.md
├── LICENSE                   # MIT
├── references/               # On-demand domain knowledge
│   ├── prompt-template.md    # Six-part prompt template + three variants
│   ├── model-notes.md        # Built-in Muse Video capability limits (measured)
│   ├── consistency.md        # Character-consistency tactics
│   ├── dialogue.md           # Dialogue conventions (Taiwan-accented Mandarin default)
│   ├── stitch-workflow.md    # Segment → stitch → verify
│   └── cases/                # Case library (INDEX + dated case cards)
├── bin/
│   └── extract_frames.py     # Frame-extraction self-check script
└── tests/
    └── test_extract_frames.py # Seven unit tests (Python unittest)
```

### Install

```bash
git clone https://github.com/yc337799/muse-video-prompt-skill.git
# Drop into your agent's skills directory, e.g.:
#   Claude Code → ~/.claude/skills/muse-video-prompt-skill/
```

### Fits / doesn't fit

- ✅ Video prompt experiments, short video generation, multi-segment long videos, prompt craft
- ❌ Projects needing strong face-lock → use Seedance / third-party video models (this skill will tell you so)

---

## 简体中文

做 AI 短视频最难的不是点"生成"，而是**提示词写得准、长片拼得连贯、人物一致性管理**。
这个 skill 是一套为 Muse 内置视频打磨的实战工作流：

- **六段式提示词模板**：时长画幅 / 人物 / 场景 / 节拍时间轴 / 镜头语言 / 声音 / 对白 / 限制清单，另有 POV 生活流、口播、多段长片三个变体
- **多段拼接**：按节拍拆段，用 snapshot 接续以提高上下文连续性的概率（不保证人物身份、脸部或服装一致）；编码参数兼容时用 FFmpeg stream copy 拼接，避免重新编码
- **抽帧验证**：每段自动抽帧自查，哪些吃进提示词、哪些偏了，白纸黑字写清楚
- **诚实线**：内置视频锁脸弱、参考图不一定像——动手前先说边界，不拿话术包装
- **案例库**：每个实验沉淀一张案例卡（提示词要点 / 结果 / 偏差 / 教训），随用随长

### 和 `muse-video-skill` 的区别

[LuoJiangYong/muse-video-skill](https://github.com/LuoJiangYong/muse-video-skill)（MIT）是优秀的**前期策划引擎**（剧本/分镜/美术 → 编译成下游模型指令），它的工程化思想（thin center + 按需加载 + 确定性脚本）是本 skill 的架构蓝本。
本 skill 定位不同：**内置视频的提示词与制作工作流**——写提示词、在宿主环境提供兼容生成工具时生成、拼接、验证。生成工具并不由本仓库提供；缺失时仍可使用提示词模板和手动工作流。

### 适用与不适用

- ✅ 视频提示词实验、短视频生成、多段拼长片、提示词写法打磨
- ❌ 需要强锁脸的项目 → 走 Seedance / 第三方视频模型（本 skill 会明确告诉你）

### 安全说明

本 skill 带有辅助脚本 `bin/extract_frames.py`，以及 `tests/test_extract_frames.py` 中的 7 项单元测试。脚本调用本地 `ffprobe` 读取视频时长，并调用 `ffmpeg` 抽帧为 PNG；不会发起网络请求、下载文件或读取凭据。运行前请先检查脚本内容、输入文件和输出路径，只在信任代码来源并理解其操作范围时才批准执行。不想运行脚本也没关系：六段式模板和 `references/` 里的手工抽帧检查不需要脚本。

## License

MIT © 2026 Mason Mosen

---

## More from MOSEN

- [ip-picture-workshop](https://github.com/masonmosen/ip-picture-workshop) — Photo + text → multi-page illustrated IP carousel.
- [mason-opc-motion-video](https://github.com/masonmosen/mason-opc-motion-video) — Talking-head video + script → editable motion-graphics video.
- [mosen-ad-studio](https://github.com/masonmosen/mosen-ad-studio) — Brand ads & product promos made entirely as code.
- [remake-depth-breakdown](https://github.com/masonmosen/remake-depth-breakdown) — Reference video → depth video + Seedance-ready prompts.
- [cueshot-starter-skills](https://github.com/masonmosen/cueshot-starter-skills) — Free starter skills for AI video shot planning & review.
- [reference-video-blueprint](https://github.com/masonmosen/reference-video-blueprint) — Authorized reference video → original Prompt Contract.
