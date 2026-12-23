"""The statements an object is written in, each rendering its own run in a guide and showing itself."""

import dataclasses
from typing import ClassVar

from .element import Element, cite_all, more_lines, reason_label
from .model import RESTS_ON, TRACE, KnowledgeObject, say

# A reason (a principle's premise, a point's why, a step's how, a guide's why) may be an object instead of a sentence,
# printed as its summary. `see` holds what the element cites: an object, a tuple of them, or `lambda: module.name` for
# one defined later, which is how two guides cite each other without a circular import.


@dataclasses.dataclass(frozen=True)
class Point(Element):
    """A claim a reader acts on, with the reason that lets them check it."""

    relations: ClassVar[dict] = {"why": RESTS_ON, "see": TRACE}
    claim: str
    why: str | KnowledgeObject = ""
    more: tuple = ()
    see: object = None

    def said(self):
        return (("why", self.why),)

    def shown(self, names):
        return (
            f"{self.claim} — {reason_label(names, self.why)}"
            if self.why
            else self.claim
        )

    @classmethod
    def render_run(cls, run, whole):
        out = []
        for item in run:
            out.append(
                f"- **{item.claim}**{' ' + say(item.why) if item.why else ''}{cite_all(item.see, whole)}"
            )
            out += more_lines(item, "  ")
        return out


@dataclasses.dataclass(frozen=True)
class Step(Element):
    """One action in an order that matters, with how to do it."""

    relations: ClassVar[dict] = {"how": RESTS_ON, "see": TRACE}
    do: str
    how: str | KnowledgeObject = ""
    more: tuple = ()
    see: object = None

    def said(self):
        return (("how", self.how),)

    def shown(self, names):
        return f"{self.do} — {reason_label(names, self.how)}" if self.how else self.do

    @classmethod
    def render_run(cls, run, whole):
        out = []
        for n, item in enumerate(run, 1):
            out.append(
                f"{n}. **{item.do}**{' ' + say(item.how) if item.how else ''}{cite_all(item.see, whole)}"
            )
            out += more_lines(item, "   ")
        return out


@dataclasses.dataclass(frozen=True)
class Case(Element):
    """What to do in one situation: a row of a when-then table."""

    relations: ClassVar[dict] = {"see": TRACE}
    when: str
    do: str
    see: object = None

    def shown(self, names):
        return f"when {self.when}: {self.do}"

    @classmethod
    def render_run(cls, run, whole):
        return ["| When | Do |", "| --- | --- |"] + [
            f"| {c.when} | {c.do}{cite_all(c.see, whole)} |" for c in run
        ]


@dataclasses.dataclass(frozen=True)
class Question(Element):
    """A question the reader answers about their own work."""

    relations: ClassVar[dict] = {"see": TRACE}
    ask: str
    more: tuple = ()
    see: object = None

    def shown(self, names):
        return self.ask

    @classmethod
    def render_run(cls, run, whole):
        out = []
        for item in run:
            out.append(f"- {item.ask}{cite_all(item.see, whole)}")
            out += more_lines(item, "  ")
        return out


@dataclasses.dataclass(frozen=True)
class Rejected(Element):
    """An option weighed and not taken, with why: a row of a rejected-options table."""

    relations: ClassVar[dict] = {"see": TRACE}
    option: str
    why: str
    see: object = None

    def shown(self, names):
        return f"{self.option} ({self.why})"

    @classmethod
    def render_run(cls, run, whole):
        return ["| Rejected | Why not |", "| --- | --- |"] + [
            f"| {r.option} | {r.why}{cite_all(r.see, whole)} |" for r in run
        ]


@dataclasses.dataclass(frozen=True)
class Measure(Element):
    """One measured value, with its unit and how it was measured: a row of a measurements table."""

    relations: ClassVar[dict] = {"see": TRACE}
    what: str
    value: object  # a number, or a string when the value is not one number
    unit: str = ""
    method: str = ""
    see: object = None

    def shown(self, names):
        unit = f" {self.unit}" if self.unit else ""
        method = f" ({self.method})" if self.method else ""
        return f"{self.what}: {self.value}{unit}{method}"

    @classmethod
    def render_run(cls, run, whole):
        return ["| Measured | Value | How |", "| --- | --- | --- |"] + [
            f"| {m.what} | {m.value}{' ' + m.unit if m.unit else ''} | {m.method}{cite_all(m.see, whole)} |"
            for m in run
        ]


@dataclasses.dataclass(frozen=True)
class Principle(Element):
    """A claim argued, not listed: `because` is the chain of premises that makes it hold, each following from the ones
    before, and `so` is what follows from it for the reader's action."""

    relations: ClassVar[dict] = {"because": RESTS_ON, "see": TRACE}
    claim: str
    because: tuple = ()
    so: tuple = ()
    see: object = None

    def said(self):
        return tuple((f"because[{i}]", b) for i, b in enumerate(self.because))

    def shown(self, names):
        return self.claim

    @classmethod
    def render_run(cls, run, whole):
        out = []
        for n, p in enumerate(run):
            out += ([""] if n else []) + [f"**{p.claim}**{cite_all(p.see, whole)}"]
            premises = [say(b) for b in p.because]
            out += (
                (["", "Because:"] + [f"{i}. {b}" for i, b in enumerate(premises, 1)])
                if premises
                else []
            )
            out += (["", "So:"] + [f"- {c}" for c in p.so]) if p.so else []
        return out


@dataclasses.dataclass(frozen=True)
class Command(Element):
    """A shell command, written as it is run: a run of them is one code block."""

    line: str

    def shown(self, names):
        return f"`{self.line}`"

    @classmethod
    def render_run(cls, run, whole):
        return ["```bash", *(c.line for c in run), "```"]


@dataclasses.dataclass(frozen=True)
class Code(Element):
    """A block of code in its own language, written as the reader would write it: each element is one fenced block."""

    language: str
    lines: tuple

    def shown(self, names):
        lines = [self.lines] if isinstance(self.lines, str) else list(self.lines)
        return f"[{self.language}] {len(lines)} lines"

    @classmethod
    def render_run(cls, run, whole):
        out = []
        for n, code in enumerate(run):
            out += ([""] if n else []) + [f"```{code.language}", *code.lines, "```"]
        return out


@dataclasses.dataclass(frozen=True)
class Unknown(Element):
    """A reason not yet known: satisfies `because` while warning in every briefing until replaced or removed."""

    note: str = ""

    def shown(self, names):
        return f"unknown: {self.note}" if self.note else "unknown"
