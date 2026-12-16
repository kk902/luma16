"""Summarize opt-in, locally exported sessions. No participant identifiers."""
import argparse
import json
from collections import defaultdict
from statistics import median

from luma16 import WORDS, read_table


def validate(packet):
    if not isinstance(packet, dict) or packet.get("schema") != "luma-study/1":
        raise ValueError("unsupported study schema")
    task, arm, lang = (packet.get(k) for k in ("task", "arm", "lang"))
    if task not in ("listen", "compose", "recall") or lang not in ("en", "zh"):
        raise ValueError("unknown task or language")
    if arm not in (("a", "b") if task == "listen" else ("standard",)):
        raise ValueError("unknown arm")
    stimuli = read_table("benchmarks/listening.tsv")
    trials = packet.get("trials")
    if not isinstance(trials, list) or len(trials) != 8:
        raise ValueError("incomplete session")
    seen = set()
    for trial in trials:
        if not isinstance(trial, dict):
            raise ValueError("invalid trial")
        item, choice, elapsed = (trial.get(k) for k in ("item", "choice", "ms"))
        if not isinstance(item, str) or not isinstance(choice, str):
            raise ValueError("missing form")
        if type(elapsed) is not int or not 0 <= elapsed <= 86400000:
            raise ValueError("invalid duration")
        if task == "listen":
            pairs = [{row[arm+"1"], row[arm+"2"]} for row in stimuli]
            matching = [i for i, pair in enumerate(pairs) if item in pair and choice in pair]
            if len(matching) != 1:
                raise ValueError("invalid audio choice")
            seen.add(matching[0])
        else:
            for w in (item, choice):
                if (w not in WORDS or WORDS[w]["kind"] != "noun"
                        or ("-" in w) != (task == "compose")):
                    raise ValueError("invalid lexical choice")
            seen.add(item)
    if len(seen) != len(trials):
        raise ValueError("repeated item")
    audio = packet.get("audio", "legacy") if task == "listen" else None
    if audio not in (None, "legacy", "kokoro-sara-1", "phones-2", "female-3") or (task == "listen" and audio is None):
        raise ValueError("unknown recording set")
    return task, arm, lang, audio


def aggregate(packets):
    groups = defaultdict(list)
    for packet in packets:
        groups[validate(packet)].extend(packet["trials"])
    return [{"task": task, "arm": arm, "lang": lang, "audio": audio, "sessions": len(rows)//8,
             "correct": sum(r["choice"] == r["item"] for r in rows),
             "trials": len(rows), "median_ms": median(r["ms"] for r in rows)}
            for (task, arm, lang, audio), rows in sorted(groups.items())]


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("files", nargs="+", type=argparse.FileType("r", encoding="utf-8"))
    print(json.dumps(aggregate(json.load(f) for f in cli.parse_args().files), indent=2))
