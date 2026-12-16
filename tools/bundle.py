"""Build the offline learning site and versioned language data in dist/."""
import hashlib
import json
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from luma16 import ROOT, WORDS, __version__
from tools.bridge import patterns
from tools.meaning import analyze
from tools.practice import exercises
from tools.site import generate


def lines(rows):
    return "".join(json.dumps(row, ensure_ascii=False) + "\n" for row in rows).encode()


def bundle(dest):
    dest = Path(dest)
    dest.mkdir(parents=True, exist_ok=True)
    site = ROOT / "docs"
    if generate().encode() != (site / "data.js").read_bytes():
        raise ValueError("regenerate the site first")
    # Whitelist the public assets rather than archiving the working directory.
    static = {name: (site / name).read_bytes() for name in (
        "index.html", "style.css", "app.js", "codec.js", "speech.js", "data.js", "study.js", "syllables.wav")}
    for clip in sorted((site / "sounds").glob("*.wav")):
        static["sounds/" + clip.name] = clip.read_bytes()
    for clip in sorted((site / "drill").glob("*.wav")):
        static["drill/" + clip.name] = clip.read_bytes()
    data = {name: (ROOT / name).read_bytes() for name in (
        "audio/luma-female", "spec/v1.0.md", "spec/grammar.ebnf", "spec/v1-vectors.json", "spec/bridge.md",
        "spec/v0.5.md", "spec/v0.1.md", "spec/sounds.md", "spec/meaning.md",
        "dictionary/categories.tsv", "dictionary/words.tsv", "dictionary/opposites.tsv",
        "dictionary/relations.tsv", "corpus/examples.tsv")}
    data.update({"lexicon.jsonl": lines(analyze(word) for word in WORDS),
                 "syntax-drills.jsonl": lines(exercises()), "rules.jsonl": lines(patterns())})
    sums = []
    for kind, files in (("offline", static), ("data", data)):
        files["LICENSE"] = (ROOT / "LICENSE").read_bytes()
        target = dest / f"luma16-{__version__}-{kind}.zip"
        with ZipFile(target, "w") as archive:
            for name, content in sorted(files.items()):
                archive.writestr(ZipInfo(name), content, compress_type=ZIP_DEFLATED)
        sums.append(hashlib.sha256(target.read_bytes()).hexdigest() + "  " + target.name)
    (dest / "SHA256SUMS").write_text("\n".join(sums)+"\n", encoding="ascii")


if __name__ == "__main__":
    bundle(ROOT / "dist")
