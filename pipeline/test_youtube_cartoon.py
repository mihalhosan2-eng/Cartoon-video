import tempfile
import unittest
from pathlib import Path

from youtube_cartoon import SCENES, VIDEO_CONFIG, parse_srt, validate_scenes, write_srt


class SceneValidationTests(unittest.TestCase):
    def test_scenes_are_contiguous_and_match_target_duration(self):
        self.assertEqual(validate_scenes(), VIDEO_CONFIG["target_duration_seconds"])

    def test_rejects_empty_scene_list(self):
        with self.assertRaises(ValueError):
            validate_scenes([])

    def test_rejects_gap_between_scenes(self):
        scenes = [dict(SCENES[0]), dict(SCENES[1])]
        scenes[1]["start_sec"] += 1
        with self.assertRaises(ValueError):
            validate_scenes(scenes)

    def test_rejects_non_positive_duration(self):
        scenes = [dict(SCENES[0])]
        scenes[0]["duration_sec"] = 0
        with self.assertRaises(ValueError):
            validate_scenes(scenes)

    def test_scene_assets_exist(self):
        assets = Path(__file__).parent / "assets"
        for item in SCENES:
            self.assertTrue((assets / item["image_file"]).is_file(), item["image_file"])


class SubtitleParsingTests(unittest.TestCase):
    def test_parses_srt_and_removes_transcription_ad(self):
        content = """1
00:00:00,040 --> 00:00:02,379
(Ever wonder how people transcribe so fast? Scriptivox.com. It's free.) আসসালামু আলাইকুম

2
00:00:02,379 --> 00:00:03,640
শুরু হয় একটা ছোট্ট
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "voiceover.srt"
            path.write_text(content, encoding="utf-8")
            cues = parse_srt(path)

        self.assertEqual(len(cues), 2)
        self.assertAlmostEqual(cues[0].start, 0.040)
        self.assertEqual(cues[0].text, "আসসালামু আলাইকুম")
        self.assertAlmostEqual(cues[1].end, 3.640)

    def test_rejects_invalid_cue_duration(self):
        content = """1
00:00:03,000 --> 00:00:02,000
Invalid timing
"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "invalid.srt"
            path.write_text(content, encoding="utf-8")
            with self.assertRaises(ValueError):
                parse_srt(path)

    def test_included_voiceover_assets_are_valid(self):
        assets = Path(__file__).parent / "assets"
        self.assertTrue((assets / "voiceover.mp3").is_file())
        cues = parse_srt(assets / "voiceover.srt")
        self.assertEqual(len(cues), 98)
        self.assertNotIn("Scriptivox", cues[0].text)
        self.assertLess(cues[-1].end, VIDEO_CONFIG["target_duration_seconds"])

    def test_write_srt_roundtrip(self):
        cues = parse_srt(Path(__file__).parent / "assets" / "voiceover.srt")
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "roundtrip.srt"
            write_srt(path, cues)
            self.assertEqual(parse_srt(path), cues)


if __name__ == "__main__":
    unittest.main()
