"""onsei.py のテスト（標準ライブラリの unittest だけで動く。whisper は使わない）。

実行方法:
    python -m unittest discover -s tests -v
"""

import io
import os
import sys
import unittest
from contextlib import redirect_stderr

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import onsei  # noqa: E402


class FormatLrcTimestampTest(unittest.TestCase):
    def test_under_one_minute(self):
        self.assertEqual(onsei.format_lrc_timestamp(5.0), "00:05.00")
        self.assertEqual(onsei.format_lrc_timestamp(12.346), "00:12.35")

    def test_over_one_minute(self):
        self.assertEqual(onsei.format_lrc_timestamp(75.5), "01:15.50")
        self.assertEqual(onsei.format_lrc_timestamp(600.0), "10:00.00")

    def test_rounding_carries_into_next_minute(self):
        # 以前は 59.996 秒が「00:60.00」になっていた
        self.assertEqual(onsei.format_lrc_timestamp(59.996), "01:00.00")
        self.assertEqual(onsei.format_lrc_timestamp(119.999), "02:00.00")

    def test_zero(self):
        self.assertEqual(onsei.format_lrc_timestamp(0), "00:00.00")


class SegmentsToLrcLinesTest(unittest.TestCase):
    def test_lines(self):
        segments = [
            {"start": 0.0, "text": "一行目"},
            {"start": 61.25, "text": "二行目"},
        ]
        self.assertEqual(
            onsei.segments_to_lrc_lines(segments),
            ["[00:00.00]一行目", "[01:01.25]二行目"],
        )


class MainTest(unittest.TestCase):
    def test_missing_audio_file(self):
        with redirect_stderr(io.StringIO()):
            self.assertEqual(onsei.main(["no_such_file.mp3"]), 1)


if __name__ == "__main__":
    unittest.main()
