import hashlib
import json
import unittest

from luma16 import WORDS, ROOT, decode, encode, parse, render
from tools.bridge import meaning, restore, translate, tokens
from tools.meaning import EXAMPLES
from tools.practice import exercises


class StandardTest(unittest.TestCase):
    def test_outer_and_inner(self):
        stem = "yu sena ke ta ama mi"
        for tail, outer, inner in [("", None, None), (" ka", None, "ka"),
                                   (" u ka", "ka", None), (" ka u ka", "ka", "ka")]:
            text = stem + tail
            node = parse(text)
            self.assertEqual(node["question"], outer)
            self.assertEqual(node["object"]["clause"]["question"], inner)
            self.assertEqual(render(node), text)
            self.assertEqual(restore(meaning(text)), text)
            self.assertEqual(decode(encode(text)), text)
        self.assertEqual(tokens(stem + " u")[-1]["roots"], [])
        for bad in ("u", "mi ama yu u", stem + " u u", "mi sena u ke mi ama yu"):
            with self.assertRaises(ValueError):
                parse(bad)

    def test_practice(self):
        drills = list(exercises())
        self.assertEqual({x["focus"] for x in drills}, {w for w in WORDS if not EXAMPLES[w]})
        for row in drills:
            self.assertIn(row["focus"], row["text"].split())
            self.assertEqual(restore(meaning(row["text"])), row["text"])
            self.assertEqual(decode(encode(row["text"])), row["text"])

    def test_ambiguity(self):
        options = translate("I read the book.", "en")["options"]
        self.assertEqual({o["luma"] for o in options}, {"mi sula puka", "mi pa sula puka"})
        self.assertEqual(translate("Did you buy an apple?", "en")["luma"], "yu pa leha pomi ka")

    def test_reference_vectors(self):
        vectors = json.loads((ROOT / "spec/v1-vectors.json").read_text(encoding="utf-8"))
        for row in vectors:
            text = row["text"]
            self.assertEqual(encode(text).hex(), row["hex"])
            self.assertEqual(decode(bytes.fromhex(row["hex"])), text)
            self.assertEqual(meaning(text), row["packet"])
            self.assertEqual(restore(row["packet"]), text)

    def test_v08_dictionary_prefix(self):
        data = (ROOT / "dictionary/words.tsv").read_bytes()
        self.assertEqual(hashlib.sha256(data.split(b"u\tboundary\t")[0]).hexdigest(),
                         "545c335d2b67b9810212de6d49499855edf15dc77057a53729a6e89c6caa5346")
