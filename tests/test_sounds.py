import unittest
from tools import sounds, packed


class SoundTest(unittest.TestCase):
    def test_space(self):
        forms = sounds.candidates()
        self.assertEqual(len(set(forms)), 3600)
        self.assertTrue(all(len(sounds.split(w)) == 2 for w in forms))
        self.assertEqual(sounds.ipa("yu"), "ˈju")
        self.assertLess(sounds.distance("mi", "ni"), sounds.distance("mi", "ka"))

    def test_indices(self):
        for width, limit in [(6, 60), (11, 2048), (12, 4096)]:
            for n in (0, 1, 3, 8, 17, limit):
                data = list(range(n))
                self.assertEqual(packed.unpack(packed.pack(data, width)), (width, data))
            with self.assertRaises(ValueError):
                packed.pack([limit], width)
        for bad in [b"", bytes.fromhex("01060000000101"), bytes.fromhex("020600000000")]:
            with self.assertRaises(ValueError):
                packed.unpack(bad)

    def test_syllable_recordings(self):
        import wave
        import sys
        from array import array
        from luma16 import ROOT

        recordings = set()
        for syllable in sounds.SYLLABLES:
            with self.subTest(syllable=syllable):
                with wave.open(str(ROOT / "docs/sounds" / (syllable + ".wav"))) as wav:
                    self.assertEqual((wav.getframerate(), wav.getnchannels(), wav.getsampwidth()),
                                     (24000, 1, 2))
                    raw = wav.readframes(wav.getnframes())
                recordings.add(raw)
                samples = array("h", raw)
                if sys.byteorder == "big":
                    samples.byteswap()
                self.assertFalse(any(samples[:2400]))
                self.assertFalse(any(samples[-2400:]))
                self.assertLess(max(map(abs, samples)), 32767)
                active = [x for x in samples if abs(x) > 65]
                self.assertGreater(len(active), 2400)
                rms = (sum(x*x for x in active)/len(active))**0.5
                self.assertTrue(2000 < rms < 6000, rms)
        self.assertEqual(len(recordings), 60)
