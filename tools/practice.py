"""Export labelled syntax exercises, separate from authored parallel examples."""
import json

from luma16 import WORDS, parse
from tools.meaning import EXAMPLES


def exercises():
    for form, row in WORDS.items():
        if EXAMPLES[form]:
            continue
        kind = row["kind"]
        if kind == "noun":
            # A lexical frame for the learner to interpret, not a factual claim.
            if row["category"] in {"05", "06", "08", "09", "10", "11", "18", "20", "22"}:
                text = f"yu luki {form} ka"
            elif row["category"] in {"13", "14", "16", "23", "24", "25", "31"}:
                text = f"pi fu pilo {form}"
            else:
                text = f"pe susa {form}"
        elif kind == "verb":
            text = f"yu {form} ki"
        elif kind == "adj":
            text = f"ki li {form}"
        elif kind == "intransitive":
            text = f"ni {form}"
        else:
            raise ValueError(f"missing authored example for {form}")
        parse(text)
        yield {"source": "syntax-drill", "focus": form, "text": text}


if __name__ == "__main__":
    for item in exercises():
        print(json.dumps(item, ensure_ascii=False))
