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
