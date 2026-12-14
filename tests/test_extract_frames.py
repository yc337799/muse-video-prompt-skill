"""extract_frames.py 的输入校验与输出保护测试。"""
import importlib.util
import pathlib
import subprocess
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / "bin" / "extract_frames.py"
SPEC = importlib.util.spec_from_file_location("extract_frames", SCRIPT)
extract_frames = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(extract_frames)


class ParseArgsTests(unittest.TestCase):
    def test_default_frame_count(self):
        self.assertEqual(
            extract_frames.parse_args(["extract_frames.py", "clip.mp4"]),
            ("clip.mp4", 4, "clip"),
        )

    def test_rejects_non_integer_frame_count(self):
        with self.assertRaisesRegex(ValueError, "整数"):
            extract_frames.parse_args(["extract_frames.py", "clip.mp4", "abc"])

    def test_rejects_frame_count_outside_range(self):
        for value in ("0", "-1", "101"):
            with self.subTest(value=value):
                with self.assertRaisesRegex(ValueError, "1 到 100"):
                    extract_frames.parse_args(["extract_frames.py", "clip.mp4", value])


class ExtractFramesTests(unittest.TestCase):
    def make_runner(self, duration="12.0"):
        return Mock(return_value=SimpleNamespace(stdout=duration))

    def test_uses_no_overwrite_flag_and_even_timestamps(self):
        runner = self.make_runner()
        extract_frames.extract_frames(
            "clip.mp4", 2, "frame", runner=runner, path_exists=lambda _: False
        )
        calls = runner.call_args_list
        self.assertEqual(len(calls), 3)
        self.assertEqual(calls[1].args[0][1], "-n")
        self.assertEqual(calls[1].args[0][-1], "frame-f1.png")
        self.assertEqual(calls[2].args[0][-1], "frame-f2.png")
        self.assertEqual(calls[1].args[0][calls[1].args[0].index("-ss") + 1], "3.0")
        self.assertEqual(calls[2].args[0][calls[2].args[0].index("-ss") + 1], "9.0")

    def test_refuses_to_overwrite_existing_output_before_extracting(self):
        runner = self.make_runner()
        with self.assertRaises(FileExistsError):
            extract_frames.extract_frames(
                "clip.mp4", 2, "frame", runner=runner,
                path_exists=lambda path: path == "frame-f2.png",
            )
        self.assertEqual(runner.call_count, 1)  # ffprobe only; no ffmpeg call

    def test_rejects_invalid_or_non_positive_duration(self):
        for duration in ("", "not-a-number", "0", "-2", "nan", "inf"):
            with self.subTest(duration=duration):
                runner = self.make_runner(duration)
                with self.assertRaisesRegex(ValueError, "时长"):
                    extract_frames.extract_frames(
                        "clip.mp4", 1, "frame", runner=runner,
                        path_exists=lambda _: False,
                    )
                self.assertEqual(runner.call_count, 1)

    def test_ffprobe_failure_is_not_swallowed(self):
        runner = Mock(side_effect=subprocess.CalledProcessError(1, ["ffprobe"]))
        with self.assertRaises(subprocess.CalledProcessError):
            extract_frames.extract_frames(
                "missing.mp4", 1, "frame", runner=runner,
                path_exists=lambda _: False,
            )


if __name__ == "__main__":
    unittest.main()
