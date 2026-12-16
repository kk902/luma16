import unittest
from tools.inventory import assign, inventory, snapshot
from tools.bridge import restore, meaning
from tools.packed import pack, unpack
from tools.site import generate
from luma16 import read_table, ROOT


class ReleaseTest(unittest.TestCase):
    def test_v05_entries_unchanged(self):
        # All fields of the first 1,024 roots and 32 compounds, sorted by ID.
        self.assertEqual(snapshot(), "f0115faad81af82c78f4c6699d8a4ead0cd0277e45bae42197021760e5da2179")

    def test_assignment(self):
        rows = inventory()
        locked = {r["form"]: r["category"] for r in rows[:1024]}
        new = rows[1024:2048]
        self.assertEqual(list(assign(locked, [r["category"] for r in new])),
                         [r["form"] for r in new])
        indices = [int(r["id"][1:]) for r in rows]
        self.assertEqual(unpack(pack(indices, 11)), (11, indices))
        self.assertEqual(len({r["category"] for r in rows}), 32)

    def test_lessons_and_site(self):
        self.assertEqual(generate(), (ROOT / "docs/data.js").read_text(encoding="utf-8"))
        for unit in read_table("lessons/units.tsv"):
            for text in unit["phrases"].split("|"):
                self.assertEqual(restore(meaning(text)), text)
