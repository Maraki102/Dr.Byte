"""Offline checks for the autopilot scripts:  python -m unittest scripts/test_autopilot.py"""
from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import comments_dub  # noqa: E402
import make_shorts  # noqa: E402
from ytlib import ass_captions, group_words, media_duration, srt_captions, words_in_range  # noqa: E402

WORDS = [{"word": w, "start": i * 0.5, "end": i * 0.5 + 0.4}
         for i, w in enumerate("Me or GTA. You have five seconds to choose now".split())]


class Captions(unittest.TestCase):
    def test_groups_break_at_three_words_and_punctuation(self):
        groups = [[w["word"] for w in g] for g in group_words(WORDS)]
        self.assertEqual(groups[0], ["Me", "or", "GTA."])
        self.assertTrue(all(len(g) <= 3 for g in groups))

    def test_words_in_range_shift_to_zero(self):
        part = words_in_range(WORDS, 1.5, 3.0)
        self.assertEqual(part[0]["word"], "You")
        self.assertAlmostEqual(part[0]["start"], 0.0)

    def test_ass_highlights_each_spoken_word_once(self):
        ass = ass_captions(WORDS, 1080, 1920)
        self.assertEqual(ass.count("Dialogue:"), len(WORDS))
        self.assertIn("PlayResY: 1920", ass)
        self.assertIn("\\c&H00E6FF&", ass)

    def test_srt_numbering(self):
        self.assertTrue(srt_captions(WORDS).startswith("1\n00:00:00,000 --> "))


class Comments(unittest.TestCase):
    def test_questions_first_then_likes(self):
        raw = {"data": {"items": [
            {"id": "a", "snippet": {"totalReplyCount": 0, "topLevelComment": {"snippet": {
                "authorDisplayName": "x", "textOriginal": "lol", "likeCount": 50}}}},
            {"id": "b", "snippet": {"totalReplyCount": 1, "topLevelComment": {"snippet": {
                "authorDisplayName": "y", "textOriginal": "part 2?", "likeCount": 2}}}},
        ]}}
        parsed = comments_dub.parse_comments(raw)
        self.assertEqual([c["thread_id"] for c in parsed], ["b", "a"])
        self.assertIn("Reply:", comments_dub.reply_sheet(parsed, "vid"))

    def test_atempo_stays_in_range(self):
        for stage in comments_dub.atempo_chain(3.0).split(","):
            self.assertTrue(0.5 <= float(stage.split("=")[1]) <= 2.0)


class Video(unittest.TestCase):
    def test_short_is_vertical_with_captions(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp) / "src.mp4"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "testsrc=size=1280x720:rate=30",
                            "-f", "lavfi", "-i", "sine=frequency=440", "-t", "6", "-c:v", "libx264",
                            "-pix_fmt", "yuv420p", "-c:a", "aac", str(src)], check=True)
            out = Path(tmp) / "short-1.mp4"
            make_shorts.make_short(src, 1.0, 4.0, WORDS, out)
            probe = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                    "stream=width,height", "-of", "json", str(out)],
                                   capture_output=True, text=True, check=True)
            stream = json.loads(probe.stdout)["streams"][0]
            self.assertEqual((stream["width"], stream["height"]), (1080, 1920))
            self.assertAlmostEqual(media_duration(out), 3.0, delta=0.2)

    def test_segment_validation(self):
        with self.assertRaises(ValueError):
            make_shorts.parse_segment("40-12")

    def test_thumbnail_simple_fallback(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "t.jpg"
            subprocess.run([sys.executable, str(HERE / "thumbnail.py"), "--text", "He switched devices",
                            "--simple", "--out", str(out)], check=True, capture_output=True)
            self.assertLess(out.stat().st_size, 2 * 1024 * 1024)

    def test_thumbnail_headline_markup(self):
        sys.path.insert(0, str(HERE))
        from thumbnail import headline_html
        self.assertEqual(headline_html("Your *laptop* lies"), 'Your <span class="hl">laptop</span> lies')
        self.assertEqual(headline_html("Stop at 100%"), 'Stop at <span class="hl">100%</span>')
        self.assertNotIn("<b>", headline_html("<b>hi</b> there"))

    def test_thumbnail_html_render(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "t.jpg"
            res = subprocess.run([sys.executable, str(HERE / "thumbnail.py"), "--text", "Your *laptop* is lying",
                                  "--out", str(out)], capture_output=True, text=True)
            self.assertEqual(res.returncode, 0, res.stderr)
            self.assertNotIn("fallback", res.stdout)
            self.assertEqual(Image.open(out).size, (1920, 1080))
            self.assertLess(out.stat().st_size, 2 * 1024 * 1024)


class CompetitorTests(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(HERE))
        import competitors
        self.c = competitors

    def test_iso_duration(self):
        self.assertEqual(self.c.iso_duration("PT1M5S"), 65)
        self.assertEqual(self.c.iso_duration("PT1H2M"), 3720)
        self.assertIsNone(self.c.iso_duration(None))

    def test_outliers_per_kind(self):
        vids = [{"id": str(i), "title": "t", "views": v, "kind": k}
                for i, (v, k) in enumerate([(100, "long"), (110, "long"), (90, "long"), (500, "long"),
                                            (1000, "short"), (1200, "short"), (900, "short"), (None, "short")])]
        hits = self.c.find_outliers(vids)
        self.assertEqual([h["views"] for h in hits], [500])
        self.assertAlmostEqual(hits[0]["score"], 4.76, places=2)

    def test_parse_composio_json(self):
        data = {"data": {"items": [{"id": "abc", "snippet": {"title": "Why your phone lies?"},
                                    "statistics": {"viewCount": "1500000"},
                                    "contentDetails": {"duration": "PT45S"}}]}}
        v = self.c.parse_api_json(data)[0]
        self.assertEqual((v["id"], v["views"], v["duration"], v["kind"]), ("abc", 1500000, 45, "short"))

    def test_title_features(self):
        f = self.c.title_features("Why Your iPhone Is SLOWER in 2026?")
        self.assertTrue(f["question"] and f["you"] and f["number"] and f["caps_word"])
        self.assertIn("why", f["curiosity_words"])


if __name__ == "__main__":
    unittest.main()
