import sys, unittest
sys.path.insert(0, "scripts")
import voiceover as v


class VoiceTests(unittest.TestCase):
    def test_alignment_to_words(self):
        al = {"characters": list("Hi you"), "character_start_times_seconds": [0, .1, .2, .3, .4, .5],
              "character_end_times_seconds": [.1, .2, .3, .4, .5, .6]}
        self.assertEqual(v.words_from_alignment(al),
                         [{"word": "Hi", "start": 0, "end": .2}, {"word": "you", "start": .3, "end": .6}])

    def test_tighten_retimes_words(self):
        w = [{"word": "a", "start": 0.5, "end": 0.8}, {"word": "b", "start": 1.8, "end": 2.0}]
        cuts, new, end = v.tighten_plan(w, max_gap=0.1)
        self.assertAlmostEqual(new[0]["start"], 0.04, places=3)      # leading silence cut
        self.assertAlmostEqual(new[1]["start"] - new[0]["end"], 0.1, places=3)  # gap now 0.1 s
        self.assertAlmostEqual(new[1]["end"] - new[1]["start"], 0.2, places=3)  # word length unchanged

    def test_punctuation_back(self):
        w = [{"word": "Hi", "start": 0, "end": .2}, {"word": "you", "start": .3, "end": .6}]
        self.assertEqual([x["word"] for x in v.attach_punctuation(w, "Hi. you!")], ["Hi.", "you!"])
        self.assertEqual(v.attach_punctuation(w, "one two three"), w)  # mismatch: untouched

    def test_no_gap_no_cut(self):
        w = [{"word": "a", "start": 0.0, "end": 0.5}, {"word": "b", "start": 0.55, "end": 1.0}]
        cuts, new, _ = v.tighten_plan(w)
        self.assertEqual(cuts, [])
        self.assertEqual(new[1]["start"], 0.55)


if __name__ == "__main__":
    unittest.main()
