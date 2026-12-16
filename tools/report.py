"""Recompute corpus and storage diagnostics. All byte counts exclude transport."""
import json
from collections import Counter
from luma16 import WORDS, parse, encode, decode, render, read_table
from tools.packed import pack
from tools.sounds import SYLLABLES, split


def report():
    totals = Counter()
    counts = Counter()
    for row in read_table("corpus/examples.tsv"):
        text = row["luma"]
        data = encode(text)
        if render(parse(text)) != text or decode(data) != text:
            raise ValueError(text)
        totals["clauses"] += 1
        totals["utf8_bytes"] += len(text.encode())
        totals["wire_bytes"] += len(data)
        roots = [root for word in text.split() if word in WORDS and WORDS[word]["kind"] != "boundary" for root in word.split("-")]
        counts.update(roots)
        if "u" in text.split():
            totals["scope_clauses"] += 1
            continue
        if data.startswith(b"\x00"):
            totals["literal_clauses"] += 1
            continue
        syllables = [SYLLABLES.index(s) for w in roots for s in split(w)]
        ids = [int(WORDS[w]["id"][1:]) for w in roots]
        totals["indices_only_6bit_bytes"] += len(pack(syllables, 6))
        for width in (11, 12):
            totals[f"indices_only_{width}bit_bytes"] += len(pack(ids, width))
    return dict(totals, distinct_roots_in_corpus=len(counts),
                roots=sum(r["id"].startswith("R") for r in WORDS.values()),
                boundaries=sum(r["id"].startswith("G") for r in WORDS.values()),
                compounds=sum("-" in w for w in WORDS))


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
