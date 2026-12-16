import datetime as dt, sys, unittest
sys.path.insert(0, "scripts")
import yt_upload as y


class YtUpload(unittest.TestCase):
    def test_always_private(self):
        m = y.build_metadata("t", "d", ["a"], "2026-12-17T17:00:00.000Z")
        self.assertEqual(m["status"]["privacyStatus"], "private")
        self.assertEqual(m["status"]["publishAt"], "2026-12-17T17:00:00.000Z")

    def test_title_limit(self):
        with self.assertRaises(y.UploadError):
            y.build_metadata("x" * 101, "d", [])

    def test_daily_18_winter(self):
        now = dt.datetime(2026, 12, 16, 12, 0, tzinfo=dt.timezone.utc)
        self.assertEqual(y.next_18_zurich(now), "2026-12-16T17:00:00.000Z")

    def test_daily_18_after_deadline(self):
        now = dt.datetime(2026, 12, 16, 17, 5, tzinfo=dt.timezone.utc)
        self.assertEqual(y.next_18_zurich(now), "2026-12-17T17:00:00.000Z")


if __name__ == "__main__":
    unittest.main()
