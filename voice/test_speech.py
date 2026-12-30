import unittest
from speech import speech_text


class SpeechTextTest(unittest.TestCase):
    def test_emphasis(self):
        self.assertEqual(speech_text("Pouring it IN. NO! Dumb AND stupid. ONCE."),
                         "Pouring it in. no! Dumb and stupid. once.")

    def test_keep_acronyms(self):
        self.assertEqual(speech_text("I T support put IT IN XYZ."), "I T support put it in XYZ.")
        self.assertEqual(speech_text("My SSD, GPU and HTML API are ALL OK."),
                         "My SSD, GPU and HTML API are all ok.")

    def test_contractions(self):
        self.assertEqual(speech_text("WE’RE IN THE SAME BOAT! I DON'T."),
                         "we’re in the same boat! I don't.")
