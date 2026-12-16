"""Predictive parser. Every branch consumes its marker before descending."""
import datetime
import re

FIELDS = ("subject", "tense", "negation", "aspect", "verb", "object", "question")
ORDER = {
    "link": ("link", "left", "right"),
    "context": ("context", "value", "clause"),
    "owner": ("owner", "possessor", "possessed"),
    "relative": ("relative", "condition", "head"),
    "embedded": ("embedded", "clause", "end"),
    "quantity": ("quantity", "measure", "qualities", "head"),
    "greeting": ("greeting",),
    "verb": ("command", "subject", "tense", "negation", "aspect", "voice",
             "verb", "object", "comparison", "standard", "question"),
}


def literal(word):
    if re.fullmatch(r"@[\w]+(?:[.-][\w]+)*", word):
        return "name"
    if not word.startswith("#"):
        return None
    value = word[1:]
    if re.fullmatch(r"\d{4}-\d\d-\d\d", value, re.ASCII):
        datetime.date.fromisoformat(value)
    elif re.fullmatch(r"\d\d:\d\d", value, re.ASCII):
        datetime.time.fromisoformat(value)
    elif not re.fullmatch(r"-?[0-9]+(?:\.[0-9]+)?(?:[A-Z]{3}|%|e[+-]?[0-9]+)?", value):
        raise ValueError("invalid numeric literal")
    return "number"


def flatten(node):
    if node is None:
        return
    if isinstance(node, str):
        yield node
    elif isinstance(node, list):
        for item in node:
            yield from flatten(item)
    elif isinstance(node, dict):
        for key, fields in ORDER.items():
            if key in node:
                for field in fields:
                    yield from flatten(node.get(field))
                return
        raise ValueError("unknown node")
    else:
        raise ValueError("invalid node")


class Parser:
    def __init__(self, text, words):
        self.tokens = text.split(" ")
        if len(self.tokens) > 256 or len(text) > 8192:
            raise ValueError("sentence too long")
        self.kinds = []
        self.pos = 0
        self.gaps = []
        for i, word in enumerate(self.tokens):
            kind = words[word]["kind"] if word in words else literal(word)
            if not kind:
                raise ValueError(f"unknown word {i+1}: {word!r}")
            self.kinds.append(kind)
        self.kinds.append("end")

    def take(self, *kinds):
        if self.kinds[self.pos] in kinds:
            self.pos += 1
            return self.tokens[self.pos-1]
        return None

    def require(self, *kinds):
        value = self.take(*kinds)
        if value is None:
            raise ValueError(f"expected {' or '.join(kinds)} at word {self.pos+1}")
        return value

    def nominal(self):
        mark = self.take("owner")
        if mark:
            return dict(owner=mark, possessor=self.nominal(), possessed=self.nominal())
        mark = self.take("relative")
        if mark:
            self.gaps.append(0)
            condition = self.clause()
            if self.gaps.pop() != 1:
                raise ValueError("relative clause requires exactly one la")
            return dict(relative=mark, condition=condition, head=self.nominal())
        mark = self.take("embedded", "quote")
        if mark:
            node = dict(embedded=mark, clause=self.clause())
            if self.take("boundary"):
                node["end"] = "u"
            return node
        atom = self.take("pronoun", "name", "number")
        if atom:
            if atom == "la":
                if not self.gaps:
                    raise ValueError("unbound la")
                self.gaps[-1] += 1
            return atom
        amount = self.take("plural")
        if not amount and self.kinds[self.pos] == "digit":
            amount = []
            while self.kinds[self.pos] == "digit":
                amount.append(self.take("digit"))
        measure = self.take("measure") if amount and amount != "mu" else None
        qualities = []
        while self.kinds[self.pos] == "adj":
            qualities.append(self.take("adj"))
        head = self.require("noun")
        if not amount and not qualities:
            return head
        return dict(quantity=amount, measure=measure, qualities=qualities, head=head)

    def clause(self):
        link = self.take("link")
        if link:
            return dict(link=link, left=self.clause(), right=self.clause())
        ctx = self.take("context")
        if ctx:
            value = self.nominal()
            return dict(context=ctx, value=value, clause=self.clause())
        greeting = self.take("greeting")
        if greeting:
            return dict(greeting=greeting)
        cmd = self.take("command")
        result = dict.fromkeys(FIELDS)
        if cmd:
            result["command"] = cmd
        else:
            result["subject"] = self.nominal()
            result["tense"] = self.take("tense")
        result["negation"] = self.take("negation")
        result["aspect"] = self.take("aspect")
        voice = self.take("voice")
        if voice:
            result["voice"] = voice
        verb = self.require("verb") if voice else self.require("verb", "intransitive", "copula")
        result["verb"] = verb
        kind = self.kinds[self.pos-1]
        if kind == "copula" and self.kinds[self.pos] == "adj":
            result["object"] = self.take("adj")
            if self.tokens[self.pos:self.pos+1] == ["ipi"]:
                result["comparison"] = self.take("verb")
                result["standard"] = self.nominal()
        elif kind != "intransitive":
            result["object"] = self.nominal()
        if not cmd:
            result["question"] = self.take("question")
        return result

    def parse(self):
        result = self.clause()
        if self.pos != len(self.tokens):
            raise ValueError(f"unexpected word {self.pos+1}: {self.tokens[self.pos]!r}")
        return result
