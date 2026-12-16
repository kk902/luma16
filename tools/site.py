"""Compile browser data deterministically, including the controlled translation tables."""
import json

import sys
from luma16 import ROOT, WORDS, read_table, LETTERS, encode, parse
from tools.bridge import patterns
from tools.sounds import SYLLABLES
from tools.meaning import RELATIONS
from tools.practice import exercises


def generate():
    examples = read_table("corpus/examples.tsv")
    lookup = {r["luma"]: i for i, r in enumerate(examples)}
    units = read_table("lessons/units.tsv")
    for unit in units:
        unit["phrases"] = [lookup[x] for x in unit["phrases"].split("|")]
    for row in examples:
        row["hex"] = encode(row["luma"]).hex()
        row["tree"] = parse(row["luma"])
    data = dict(drills={r["focus"]: r["text"] for r in exercises()},
                listening=read_table("benchmarks/listening.tsv"), words=list(WORDS.values()), categories=read_table("dictionary/categories.tsv"),
                examples=examples, rules=list(patterns()), units=units,
                letters=LETTERS, sounds=SYLLABLES, relations=RELATIONS)
    return "window.LUMA = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n"


if __name__ == "__main__":
    out = ROOT / "docs"
    artifacts = {"data.js": generate().encode(),
                 "syllables.wav": (ROOT / "audio/syllables.wav").read_bytes()}
    for name, data in artifacts.items():
        if "--check" in sys.argv:
            if (out / name).read_bytes() != data:
                raise SystemExit("Stale website data. Run python3 -m tools.site")
        else:
            (out / name).write_bytes(data)
