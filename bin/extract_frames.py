#!/usr/bin/env python3
"""抽帧自查：从视频中按时间均匀抽 N 帧，用于验证提示词是否被吃进。

用法: extract_frames.py <video> [n=4] [out_prefix]
输出: <out_prefix>-f1.png ... <out_prefix>-fN.png
"""
import math
import os
import subprocess
import sys

MAX_FRAMES = 100


def parse_args(argv):
    if len(argv) < 2 or len(argv) > 4:
        raise ValueError("usage: extract_frames.py <video> [n=4] [out_prefix]")
    video = argv[1]
    try:
        n = int(argv[2]) if len(argv) > 2 else 4
    except ValueError as exc:
        raise ValueError("帧数必须是整数") from exc
    if not 1 <= n <= MAX_FRAMES:
        raise ValueError(f"帧数必须在 1 到 {MAX_FRAMES} 之间")
    prefix = argv[3] if len(argv) > 3 else os.path.splitext(os.path.basename(video))[0]
    return video, n, prefix


def extract_frames(video, n, prefix, runner=subprocess.run, path_exists=os.path.exists):
    probe = runner(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", video],
        capture_output=True, text=True, check=True,
    )
    try:
        duration = float(probe.stdout.strip())
    except (TypeError, ValueError) as exc:
        raise ValueError("无法读取有效的视频时长") from exc
    if not math.isfinite(duration) or duration <= 0:
        raise ValueError("视频时长必须是有限的正数")

    outputs = [f"{prefix}-f{i + 1}.png" for i in range(n)]
    existing = [path for path in outputs if path_exists(path)]
    if existing:
        raise FileExistsError("为避免覆盖，以下输出文件已存在: " + ", ".join(existing))

    for i, output in enumerate(outputs):
        timestamp = duration * (i + 0.5) / n
        runner(
            ["ffmpeg", "-n", "-loglevel", "error", "-ss", str(timestamp),
             "-i", video, "-vframes", "1", output],
            check=True,
        )
        print(output)


def main(argv=None):
    argv = sys.argv if argv is None else argv
    try:
        video, n, prefix = parse_args(argv)
        extract_frames(video, n, prefix)
    except (ValueError, FileExistsError, subprocess.CalledProcessError, FileNotFoundError) as exc:
        print(f"错误: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
