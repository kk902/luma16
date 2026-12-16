"""Generate or rank all legal two-syllable forms. Run as python3 -m tools.sounds."""
import itertools
import re
import sys

VOWELS = "aeiou"
ONSETS = "ptkmnslwyhf"
SYLLABLES = tuple(c + v for c in ("", *ONSETS) for v in VOWELS)
CLOSE = ("mn", "ptk", "fs", "ie", "ou", "lh", "yw")


def split(root):
    parts = re.findall("[ptkmnslwyhf]?[aeiou]", root)
    if not parts or "".join(parts) != root:
        raise ValueError(root)
    return parts


def ipa(form):
    return " ".join("ˈ" + ".".join(split(r)).replace("y", "j")
                    for r in form.split("-"))


def cost(form):
    """Heuristic only. Penalize repeated syllables, hiatus and glide-vowel pairs."""
    a, b = split(form)
    return (len(form) + 6 * (a == b) + 5 * (len(b) == 1)
            + 8 * sum(s in ("yi", "wu") for s in (a, b)))


def distance(x, y):
    """Weighted edit distance in half-unit steps."""
    row = list(range(0, 2 * len(y) + 1, 2))
    for a in x:
        nxt = [row[0] + 2]
        for j, b in enumerate(y):
            change = 0 if a == b else 1 if any(a in g and b in g for g in CLOSE) else 2
            nxt.append(min(row[j+1] + 2, nxt[-1] + 2, row[j] + change))
        row = nxt
    return row[-1]


def candidates():
    return sorted((a + b for a, b in itertools.product(SYLLABLES, repeat=2)),
                  key=lambda word: (cost(word), word))


if __name__ == "__main__":
    print("form\tipa\tcost\tclosest")
    for word in candidates():
        near = min((distance(word, w) for w in sys.argv[1:]), default="-")
        print(word, ipa(word), cost(word), near, sep="\t")
