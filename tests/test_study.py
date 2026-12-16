import unittest
import wave
from luma16 import read_table, ROOT, WORDS
from tools.study import aggregate


class PilotTest(unittest.TestCase):
    def test_stimuli(self):
        for arm in ("a", "b"):
            trials = []
            for row in read_table("benchmarks/listening.tsv"):
                for word in row.values():
                    with wave.open(str(ROOT / "docs/drill" / (word + ".wav"))) as wav:
                        self.assertGreater(wav.getnframes(), 0)
                        self.assertTrue(any(wav.readframes(wav.getnframes())))
                self.assertTrue(row["a1"] in WORDS and row["a2"] in WORDS)
                trials.append(dict(item=row[arm+"1"], choice=row[arm+"2"], ms=500))
            packet = dict(schema="luma-study/1", task="listen", arm=arm, lang="zh", trials=trials)
            self.assertEqual(aggregate([packet])[0]["correct"], 0)
            trials[0]["choice"] = trials[0]["item"]
            self.assertEqual(aggregate([packet])[0]["correct"], 1)
            trials[-1] = trials[0]
            with self.assertRaises(ValueError):
                aggregate([packet])
