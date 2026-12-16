"""Offline checks for the autopilot scripts:  python -m unittest scripts/test_autopilot.py"""
from __future__ import annotations

import json
import re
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


class SocialPackTests(unittest.TestCase):
    def test_build_and_check(self):
        sys.path.insert(0, str(HERE))
        import json as _json
        import social_pack
        words = [{"word": w, "start": i * 0.4, "end": i * 0.4 + 0.35}
                 for i, w in enumerate("Your phone is lying to you about battery health today".split())]
        with tempfile.TemporaryDirectory() as tmp:
            wf = Path(tmp) / "words.json"
            wf.write_text(_json.dumps(words))
            out = social_pack.build(Path(tmp) / "s", wf, ["0-4"])
            data = _json.loads(out.read_text())
            entry = data["shorts"][0]
            self.assertEqual(entry["file"], "short-1.mp4")
            self.assertEqual(entry["spoken_first_2s"], "Your phone is lying to")
            self.assertIn("0 hashtags", " ".join(social_pack.problems(entry)))
            self.assertEqual(social_pack.check(Path(tmp) / "s"), 1)
            entry.update({"on_screen_hook": "Your battery is lying", "cover_text": "Battery *lies*",
                          "loop_line": "And that's why your phone...", "yt_title": "Your battery lies #shorts",
                          "yt_description": "Diagnosis #shorts", "tiktok_caption": "Diagnosis: denial.",
                          "reels_caption": "Diagnosis: denial.", "hashtags": ["#tech", "#battery", "#drbyte"],
                          "first_comment": "Whose phone is at 1% right now?"})
            (Path(tmp) / "s" / "social.json").write_text(_json.dumps(data))
            self.assertEqual(social_pack.problems(entry), [])
            self.assertEqual(social_pack.check(Path(tmp) / "s"), 0)
            self.assertTrue((Path(tmp) / "s" / "social.md").exists())

    def test_rejects_fake_urgency_and_long_hook(self):
        sys.path.insert(0, str(HERE))
        import social_pack
        e = {"on_screen_hook": "one two three four five six seven eight nine", "tiktok_caption": "Last chance only today",
             "hashtags": ["#a"], "yt_title": "x"}
        text = " ".join(social_pack.problems(e))
        self.assertIn("over 8 words", text)
        self.assertIn("fake urgency", text)
        self.assertIn("#shorts missing", text)


class AudioMixTests(unittest.TestCase):
    def test_sfx_shapes(self):
        sys.path.insert(0, str(HERE))
        import audio_mix
        w, p = audio_mix.make_whoosh(), audio_mix.make_pop()
        self.assertEqual(w.shape[1], 2)
        self.assertLessEqual(abs(w).max(), 1.0)
        self.assertLess(len(p), audio_mix.SR * 0.2)

    def test_mix_ducks_bed_and_detects_cut(self):
        sys.path.insert(0, str(HERE))
        import audio_mix
        with tempfile.TemporaryDirectory() as tmp:
            src, out = Path(tmp) / "in.mp4", Path(tmp) / "out.mp4"
            # 4 s: red then blue (a cut at 2 s); a loud tone as "voice" for the first 2 s, then silence
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=red:s=320x180:d=2",
                            "-f", "lavfi", "-i", "color=blue:s=320x180:d=2", "-f", "lavfi", "-i",
                            "sine=frequency=300:duration=2", "-filter_complex",
                            "[0:v][1:v]concat=n=2:v=1[v];[2:a]apad=pad_dur=2[a]", "-map", "[v]", "-map", "[a]",
                            "-t", "4", "-c:v", "libx264", "-c:a", "aac", str(src)], check=True)
            cuts = audio_mix.detect_cuts(src)
            self.assertTrue(any(abs(c - 2.0) < 0.2 for c in cuts), cuts)
            audio_mix.mix(src, out, None, [], [], seed=3)

            def level(start):
                r = subprocess.run(["ffmpeg", "-hide_banner", "-ss", str(start), "-t", "0.5", "-i", str(out),
                                    "-af", "volumedetect", "-f", "null", "-"], capture_output=True, text=True)
                return float(re.search(r"mean_volume: (-?[0-9.]+) dB", r.stderr).group(1))
            self.assertGreater(level(1.0), level(3.0) + 6)   # voice clearly above the bed
            self.assertGreater(level(3.0), -60)              # but the bed is there in the pause


class PauseGroupingTests(unittest.TestCase):
    def test_group_breaks_on_pause(self):
        sys.path.insert(0, str(HERE))
        from ytlib import group_words
        w = [{"word": "from", "start": 0.0, "end": 0.2}, {"word": "March", "start": 0.25, "end": 0.6},
             {"word": "I'll", "start": 1.4, "end": 1.6}, {"word": "cancel", "start": 1.65, "end": 2.0}]
        self.assertEqual([[x["word"] for x in g] for g in group_words(w)], [["from", "March"], ["I'll", "cancel"]])


class LtxClipTests(unittest.TestCase):
    def test_video_path_shapes(self):
        sys.path.insert(0, str(HERE))
        import ltx_clip
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "v.mp4"
            f.write_bytes(b"x")
            for r in (str(f), {"video": str(f)}, (str(f), 42), ({"video": str(f), "subtitles": None}, 1)):
                self.assertEqual(ltx_clip._video_path(r), str(f))
            with self.assertRaises(RuntimeError):
                ltx_clip._video_path({"video": None})


class BrollTests(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, str(HERE))
        import broll
        self.b = broll

    def _words(self):
        text = "Hook line here. You pay for four apps. You watch one. Cancel two today and keep the rest."
        out, t = [], 0.0
        for w in text.split():
            out.append({"word": w, "start": round(t, 2), "end": round(t + 0.35, 2)})
            t += 0.45
        return out

    def test_shots_skip_hook_cover_voice_without_gaps(self):
        shots = self.b.shots_from_words(self._words(), after=1.3)
        self.assertGreaterEqual(shots[0]["start"], 1.3)
        for a, c in zip(shots, shots[1:]):
            self.assertEqual(a["end"], c["start"])
        self.assertTrue(all(s["end"] - s["start"] >= 1.6 for s in shots[:-1]))
        self.assertNotIn("Hook", " ".join(s["text"] for s in shots))

    def test_guess_query_drops_filler(self):
        q = self.b.guess_query("You pay for four streaming subscriptions")
        self.assertIn("subscriptions", q)
        self.assertNotIn("you", q.split())

    def test_pick_prefers_4k_relevant_unused(self):
        base = {"duration": 10, "page": "", "author": "", "source": "pixabay"}
        cands = [dict(base, id="a", url="u", width=1920, height=1080, tags="credit card, laptop"),
                 dict(base, id="b", url="u", width=3840, height=2160, tags="credit card, laptop, payment"),
                 dict(base, id="c", url="u", width=3840, height=2160, tags="beach, sunset"),
                 dict(base, id="d", url="u", width=1280, height=720, tags="credit card laptop")]
        self.assertEqual(self.b.pick(cands, 3, set(), "credit card laptop")["id"], "b")
        self.assertEqual(self.b.pick(cands, 3, {"b"}, "credit card laptop")["id"], "a")
        self.assertIsNone(self.b.pick(cands, 3, set(), "volcano"))
        self.assertIsNone(self.b.pick(cands, 30, set(), "credit card laptop"))  # too short

    def test_commons_licence_filter_and_credits(self):
        self.assertTrue(self.b._licence_ok("Public domain"))
        self.assertTrue(self.b._licence_ok("CC BY-SA 4.0"))
        self.assertFalse(self.b._licence_ok("CC BY-NC 2.0"))
        self.assertFalse(self.b._licence_ok("Fair use"))
        plan = {"shots": [{"source": "wikimedia", "author": "A. B.", "licence": "CC BY 4.0", "page": "p"},
                          {"source": "pixabay"}, {"source": "code"}]}
        lines = self.b.credits(plan)
        self.assertIn("A. B., CC BY 4.0, via Wikimedia Commons: p", lines)
        self.assertIn("B-roll: Pixabay", lines)

    def test_env_file_never_overrides_and_is_gitignored(self):
        import os
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / ".env"
            f.write_text("BROLL_TEST_KEY=from_file\n# comment\n")
            os.environ.pop("BROLL_TEST_KEY", None)
            self.b.load_env(f)
            self.assertEqual(os.environ.pop("BROLL_TEST_KEY"), "from_file")
        r = subprocess.run(["git", "check-ignore", "-q", ".env"], cwd=HERE.parent)
        self.assertEqual(r.returncode, 0)


class TopicScoreTests(unittest.TestCase):
    def setUp(self):
        import topic_score
        self.ts = topic_score

    def test_weights_are_demand_and_velocity_double(self):
        scores = {"search_demand": 10, "trend_velocity": 10, "competition": 0,
                  "feasibility": 0, "cpm_value": 0}
        self.assertAlmostEqual(self.ts.total(scores), 40 / 7, places=2)

    def test_pass_needs_more_than_eight(self):
        self.assertFalse(self.ts.passes(8.0))
        self.assertTrue(self.ts.passes(8.05))

    def test_demand_grows_with_median_views(self):
        low = self.ts.demand_score([10, 30, 50])
        high = self.ts.demand_score([200_000, 300_000, 900_000])
        self.assertLess(low, 1)
        self.assertGreater(high, 8)
        self.assertEqual(self.ts.demand_score([]), 0)

    def test_velocity_uses_fresh_uploads(self):
        self.assertGreater(self.ts.velocity_score([5] * 30 + [150_000] * 10), 8)
        self.assertLess(self.ts.velocity_score([3] * 40), 1)

    def test_competition_is_inverted(self):
        crowded = [{"view_count": 500_000, "channel_is_verified": True}] * 20
        open_field = [{"view_count": 900, "channel_is_verified": False}] * 20
        self.assertLess(self.ts.competition_score(crowded), 2)
        self.assertGreater(self.ts.competition_score(open_field), 8)

    def test_small_channels_winning_lifts_competition_score(self):
        base = [{"view_count": 500_000, "channel_is_verified": True}] * 15
        winners = [{"view_count": 300_000, "channel_is_verified": False}] * 5
        losers = [{"view_count": 300, "channel_is_verified": False}] * 5
        self.assertGreater(self.ts.competition_score(base + winners),
                           self.ts.competition_score(base + losers))

    def test_feasibility_rubric(self):
        self.assertEqual(self.ts.feasibility_score(), 10)
        self.assertEqual(self.ts.feasibility_score(needs_faces=True, needs_paid=True), 4)
        self.assertEqual(self.ts.feasibility_score(stock_hits=3), 8)
        self.assertEqual(self.ts.feasibility_score(stock_hits=None), 10)

    def test_cpm_table(self):
        self.assertGreaterEqual(self.ts.cpm_score("credit card scam drains your bank"), 9)
        self.assertLessEqual(self.ts.cpm_score("funny cat gaming clip"), 4)
        self.assertEqual(self.ts.cpm_score("x", category="finance"), 10)

    def test_report_marks_pass_and_fail(self):
        rows = [self.ts.score_row("Good", "q1", {"search_demand": 9, "trend_velocity": 9,
                "competition": 7, "feasibility": 9, "cpm_value": 9}),
                self.ts.score_row("Weak", "q2", {"search_demand": 3, "trend_velocity": 2,
                "competition": 9, "feasibility": 9, "cpm_value": 9})]
        self.assertTrue(rows[0]["pass"])
        self.assertFalse(rows[1]["pass"])
        md = self.ts.report_md(rows)
        self.assertIn("PASS", md)
        self.assertIn("DROP", md)
        self.assertLess(md.index("Good"), md.index("Weak"))


class CommentGapTests(unittest.TestCase):
    def setUp(self):
        import comment_gaps
        self.cg = comment_gaps

    def test_classifies_questions_requests_complaints(self):
        self.assertEqual(self.cg.classify("How do I block these texts on Android?"), "question")
        self.assertEqual(self.cg.classify("Can you make a video on fake parcel apps"), "request")
        self.assertEqual(self.cg.classify("You didn't explain what to do after clicking"), "complaint")
        self.assertIsNone(self.cg.classify("Great video lol"))

    def test_reads_ytdlp_and_composio_shapes(self):
        ytdlp = {"title": "T", "description": "D",
                 "comments": [{"text": "How do I report it?", "like_count": 4, "parent": "root"},
                              {"text": "reply", "like_count": 0, "parent": "abc"}]}
        composio = {"items": [{"snippet": {"topLevelComment": {"snippet": {
            "textOriginal": "What about WhatsApp?", "likeCount": 7}}}}]}
        a = self.cg.load_comments(ytdlp)
        b = self.cg.load_comments(composio)
        self.assertEqual([c["text"] for c in a], ["How do I report it?"])
        self.assertEqual(b[0]["likes"], 7)

    def test_gaps_skip_what_the_video_already_covers(self):
        comments = [{"text": "What about WhatsApp scams?", "likes": 10},
                    {"text": "Does this happen on WhatsApp too?", "likes": 3},
                    {"text": "How do I block spam texts?", "likes": 1}]
        gaps = self.cg.find_gaps(comments, covered="how to block spam texts on your phone")
        self.assertEqual(gaps[0]["topic"], "whatsapp")
        self.assertEqual(gaps[0]["count"], 2)
        self.assertNotIn("block", [g["topic"] for g in gaps])



class ComposioUploadChunks(unittest.TestCase):
    def test_chunks_rebuild_file(self):
        import base64
        import composio_upload
        data = bytes(range(256)) * 10_000
        parts = list(composio_upload.chunks(data, 300_000))
        self.assertEqual(parts[0][1], "wb")
        self.assertTrue(all(m == "ab" for _, m, _ in parts[1:]))
        self.assertEqual(b"".join(base64.b64decode(b) for _, _, b in parts), data)

    def test_publish_time_zurich(self):
        from datetime import datetime, timezone
        import composio_upload
        now = datetime(2026, 12, 16, 11, 0, tzinfo=timezone.utc)  # 12:00 in Zurich
        self.assertEqual(composio_upload.publish_time("18:00", now), "2026-12-16T17:00:00Z")
        late = datetime(2026, 12, 16, 17, 30, tzinfo=timezone.utc)  # 18:30 Zurich -> tomorrow
        self.assertEqual(composio_upload.publish_time("18:00", late), "2026-12-17T17:00:00Z")
        with self.assertRaises(ValueError):
            composio_upload.publish_time("2026-12-16T10:00:00Z", now)

    def test_marker(self):
        import composio_upload
        self.assertEqual(composio_upload.marker("x\nS3KEY abc/1\n", "S3KEY"), "abc/1")


class PixabayAudioAndPhoneCheck(unittest.TestCase):
    def test_only_pixabay_tracks_picked(self):
        import pixabay_audio
        with tempfile.TemporaryDirectory() as d:
            lib = Path(d)
            (lib / "music").mkdir()
            for n in ("a.mp3", "b.mp3", "c.mp3"):
                (lib / "music" / n).write_bytes(b"x")
            (lib / "credits.json").write_text(json.dumps({
                "music/a.mp3": {"url": "https://pixabay.com/music/a", "moods": ["dark"]},
                "music/b.mp3": {"url": "https://example.com/b", "moods": ["dark"]},
                "music/c.mp3": {"url": "https://pixabay.com/music/c", "moods": ["happy"]}}))
            picked = [p.name for p, _ in pixabay_audio.candidates("music", "dark", lib)]
            self.assertEqual(picked, ["a.mp3"])
            self.assertEqual(pixabay_audio.candidates("sfx", "", lib), [])

    def test_phone_times_from_words(self):
        import phone_check
        with tempfile.TemporaryDirectory() as d:
            w = Path(d) / "words.json"
            w.write_text(json.dumps([{"start": i, "end": i + 0.5} for i in range(20)]))
            times = phone_check.pick_times(30.0, str(w))
            self.assertEqual(len(times), 3)
            self.assertTrue(times[0] < times[1] < times[2])
        self.assertEqual(phone_check.pick_times(10.0, None), [1.5, 5.0, 8.5])

if __name__ == "__main__":
    unittest.main()
