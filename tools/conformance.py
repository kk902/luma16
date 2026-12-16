"""Print Python fixtures for the independent JavaScript implementation."""
import json

from luma16 import encode, parse, read_table
from tools.bridge import patterns
from tools.practice import exercises


def vectors():
    rows = read_table("corpus/examples.tsv") + list(patterns())
    texts = dict.fromkeys(r["luma"] for r in rows)
    texts.update(dict.fromkeys(row["text"] for row in exercises()))
    for text in ("mi li @小林", "mi li #2024-02-29", "#1e3 emi #1000",
                 "yu sena ke ta sena ke mi ama yu u ka u", "pe no wa luki ta"):
        texts[text] = None
    return [dict(text=s, tree=parse(s), hex=encode(s).hex()) for s in texts]


if __name__ == "__main__":
    print(json.dumps(vectors(), ensure_ascii=False))
