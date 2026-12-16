"""Process one JSON request per line without network calls or persistent state."""
import json
import sys

from luma16 import __version__, encode, decode, parse
from tools.bridge import tokens, meaning, restore, translate
from tools.meaning import analyze


def handle(request):
    if not isinstance(request, dict):
        raise ValueError("expected a request object")
    op = request.get("op")
    if op == "restore":
        return restore(request.get("packet"))
    text = request.get("text")
    if not isinstance(text, str):
        raise ValueError("expected a text string")
    if op == "translate":
        lang = request.get("lang", "luma")
        if lang not in ("en", "zh", "luma"):
            raise ValueError("unsupported language")
        return translate(text, lang)
    if op == "encode":
        return encode(text).hex()
    if op == "decode":
        return decode(bytes.fromhex(text))
    operations = dict(tokens=tokens, meaning=meaning, lookup=analyze, parse=parse)
    if not isinstance(op, str) or op not in operations:
        raise ValueError("unknown operation")
    return operations[op](text)


def stream(lines):
    for line in lines:
        response = {"version": __version__}
        try:
            request = json.loads(line)
            if isinstance(request, dict) and isinstance(request.get("id"), (str, int)):
                response["id"] = request["id"]
            response["result"] = handle(request)
        except (ValueError, RecursionError) as exc:
            response["error"] = str(exc)
        yield json.dumps(response, ensure_ascii=True)


if __name__ == "__main__":
    for result in stream(sys.stdin):
        print(result, flush=True)
