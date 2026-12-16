"""Review v0.8 assignment, phonetic collisions and v0.5 compatibility."""
import hashlib
from collections import Counter, defaultdict

from luma16 import WORDS
from tools.sounds import candidates, cost, CLOSE, split


def neighbours(word):
    """Same length, one substitution within a provisional confusion group."""
    for i, char in enumerate(word):
        for group in CLOSE:
            if char in group:
                for letter in group.replace(char, ""):
                    yield word[:i] + letter + word[i+1:]


def assign(locked, domains):
    """Deterministically rank a rotating sample to limit same-domain confusions."""
    used = set(locked)
    pool = [w for w in candidates() if cost(w) <= 4 and w not in used]
    pool.sort(key=lambda w: hashlib.sha256(("luma08/" + w).encode()).digest())
    by_domain = defaultdict(set)
    initial = Counter()
    for w, category in locked.items():
        by_domain[category].add(w)
        initial[split(w)[0]] += 1
    for category in domains:
        def score(w):
            close = set(neighbours(w))
            return (len(close & by_domain[category]), len(close & used),
                    initial[split(w)[0]], len(w))
        word = min(pool[:48], key=score)
        pool.remove(word)
        used.add(word)
        by_domain[category].add(word)
        initial[split(word)[0]] += 1
        yield word


def inventory():
    return sorted((r for r in WORDS.values() if r["id"].startswith("R")),
                  key=lambda r: r["id"])


def snapshot():
    rows = sorted((r for r in WORDS.values() if (r["id"] < "R1024" and
                   r["id"].startswith("R")) or (r["id"].startswith("C") and
                   r["id"] < "C0032")), key=lambda r: r["id"])
    text = "".join("\t".join(r.values()) + "\n" for r in rows)
    return hashlib.sha256(text.encode()).hexdigest()


def pairs(rows):
    forms = {r["form"] for r in rows}
    return sorted((w, other) for w in forms for other in neighbours(w)
                  if w < other and other in forms)


if __name__ == "__main__":
    print("form\tnear\tsame_category")
    for a, b in pairs(inventory()):
        print(a, b, WORDS[a]["category"] == WORDS[b]["category"], sep="\t")
