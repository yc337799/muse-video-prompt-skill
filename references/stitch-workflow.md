# 分段生成 → 拼接 → 验证工作流

## 拆段
- 按节拍拆，每段目标约 10 秒或更短；约 10 秒来自既有实测，不是对所有模型/环境的硬上限。每段 2-3 个镜头。
- 每段提示词段首声明接续关系（见 prompt-template.md 多段模板）。

## 生成
- 第 1 段正常生成，记下返回的 `snapshot_id`。
- 第 N+1 段传入 `resume_from_snapshot_id = 第 N 段的 snapshot_id`，不重传参考图。
- 确认每段尺寸一致（ffprobe 查 width/height），不一致不拼。

## 拼接
```bash
cd <实验目录>
output="<成片名>-full.mp4"
if [ -e concat-list.txt ] || [ -e "$output" ]; then
  echo "拒绝覆盖已有文件：请先检查或手动移走 concat-list.txt / $output" >&2
  exit 1
fi
for file in seg1.mp4 seg2.mp4 seg3.mp4; do
  if [ ! -f "$file" ]; then
    echo "缺少分段文件：$file" >&2
    exit 1
  fi
done
printf "file 'seg1.mp4'\\nfile 'seg2.mp4'\\nfile 'seg3.mp4'\\n" > concat-list.txt
if ! ffmpeg -n -loglevel error -f concat -safe 0 -i concat-list.txt -c copy "$output"; then
  echo "拼接失败。请先检查 ffmpeg 错误与输出文件；不要直接覆盖或盲目重跑。" >&2
  exit 1
fi
if [ ! -s "$output" ]; then
  echo "未生成有效成片：$output" >&2
  exit 1
fi
ffprobe -v error -show_entries stream=duration -of default=noprint_wrappers=1 "$output"
```
- 编码参数兼容时 `-c copy` 可直接拼接且不重新编码；若编码参数或尺寸不兼容，先统一转码再拼。`-n` 和前置文件检查用于避免覆盖已有输出。

## 失败恢复
- **抽帧失败**：先读错误信息，确认 `python3`、`ffprobe`、`ffmpeg` 可在 `PATH` 中调用，输入视频存在且可读取。脚本会拒绝覆盖已有 PNG；若部分帧已生成，不要直接重跑同一前缀。先检查这些 PNG，确认不再需要后再手动移走/删除，或改用新的 `out_prefix` 重试。脚本不会自动清理已有文件。
- **拼接失败**：保留分段 MP4 和 `concat-list.txt` 以便排查；检查文件名、路径、容器与编码参数、分辨率和帧率。若 `ffmpeg` 已创建非空但不可播放的目标文件，先确认它确为本次失败产生且无需保留，再手动改名/移走后重试；不要使用覆盖参数绕过保护。
- **重新执行前**：确认输入分段齐全、输出目标不存在，并使用新的实验目录或明确的新文件名前缀，避免覆盖有效产物。

## 验证
- 每段 `bin/extract_frames.py <段文件> 3` 抽 3 帧看：人物/服装/场景是否吃进提示词。
- 全片在每个段交界 ±1 秒、每个关键节拍点抽帧：查换脸、服装跳变、场景断裂。
- 写结论：吃进项 / 偏差项 / 偏差原因推测；音频与动态细节列入"待用户终验"。

## 交付
- 分段文件保留（用户可能要单看某段），拼接成片为主交付。
- 统一放在 `workspace/prompt-experiments/<日期>/`，命名：`<主题>-segN.mp4` / `<主题>-full.mp4`。
