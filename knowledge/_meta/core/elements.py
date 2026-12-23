"""The statements an object is written in, each rendering its own run in a guide and showing itself."""

import dataclasses
from typing import ClassVar, cast

from .model import RESTS_ON, TRACE, Kind, KnowledgeObject, many, resolve, say

# An element is a value inside an object's field, not an object: it has no name of its own and is reached through
# the object holding it. Every string is one sentence; a field that needs several holds a tuple of them. A reason
# (a principle's premise, a point's why, a step's how, a guide's why) may be an object instead, printed as its summary.
# `see` holds
# what the element cites: an object, a tuple of them, or `lambda: module.name` for one defined later, which is how
# two guides cite each other without a circular import.


class Element:
    """Base of every element."""

    def shown(self, names: dict) -> str:
        """The element as `show` prints it, `names` giving each object's name."""
        return str(self)

    def said(self) -> tuple:
        """(field, value) of each value the element prints as a sentence."""
        return ()

    def run_kind(self) -> type:
        """What renders the element: only a kind with a `render_run` prints anything."""
        return type(self)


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
        return f"{self.claim} — {_reason(names, self.why)}" if self.why else self.claim

    @classmethod
    def render_run(cls, run, whole):
        out = []
        for item in run:
            out.append(
                f"- **{item.claim}**{' ' + say(item.why) if item.why else ''}{cite_all(item.see, whole)}"
            )
            out += _more(item, "  ")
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
        return f"{self.do} — {_reason(names, self.how)}" if self.how else self.do

    @classmethod
    def render_run(cls, run, whole):
        out = []
        for n, item in enumerate(run, 1):
            out.append(
                f"{n}. **{item.do}**{' ' + say(item.how) if item.how else ''}{cite_all(item.see, whole)}"
            )
            out += _more(item, "   ")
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
            out += _more(item, "  ")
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
class Oversize(Element):
    """A file's size debt: the Debt that carries it, and the exact line count carried."""

    relations: ClassVar[dict] = {"debt": RESTS_ON}
    debt: object
    lines: int

    def shown(self, names):
        return f"{self.lines} lines, {show_item(names, self.debt)}"


@dataclasses.dataclass(frozen=True)
class Unknown(Element):
    """A reason not yet known: satisfies `because` while warning in every briefing until replaced or removed."""

    note: str = ""

    def shown(self, names):
        return f"unknown: {self.note}" if self.note else "unknown"


class _Sentences:
    @staticmethod
    def render_run(run, whole):
        return [" ".join(run)]


def run_kind(item):
    """The kind that renders an item of a section."""
    if isinstance(item, str):
        return _Sentences
    return (
        item.run_kind() if isinstance(item, (Element, KnowledgeObject)) else type(item)
    )


def cite_all(see, whole) -> str:
    """The parenthetical citation of what `see` holds."""
    if see is None:
        return ""
    cites = [
        cast(KnowledgeObject, target).cite(whole)
        for target in map(resolve, many(resolve(see)))
    ]
    return f" ({'; '.join(cites)})"


def show_item(names: dict, raw) -> str:
    """One value of a field as `show` prints it."""
    v = resolve(raw)
    if isinstance(v, KnowledgeObject):
        return v.reference(names)
    if isinstance(v, Element):
        return v.shown(names)
    if isinstance(v, (tuple, list)):
        return ": ".join(show_item(names, part) for part in v)
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, Kind):
        return v.name
    return str(v)


def unsayable(field: str, value) -> list[str]:
    """Why a value cannot be printed as a sentence, if it cannot."""
    v = resolve(value)
    if isinstance(v, (str, KnowledgeObject)):
        return []
    return [
        f"{field}: holds {_held(v)}, which prints as no sentence: write a string or name an object"
    ]


def item_problems(field: str, raw) -> list[str]:
    """Why a section cannot print an item, or what the item cites."""
    item = resolve(raw)
    if not hasattr(run_kind(item), "render_run"):
        return [
            f"{field}: holds {_held(item)}, which renders nothing: a section holds sentences, elements that print, guides and documents"
        ]
    if isinstance(item, str):
        return []
    found = [
        p
        for name, value in cast(Element, item).said()
        for p in unsayable(f"{field}.{name}", value)
    ]
    try:
        see = resolve(getattr(item, "see", None))
        targets = [] if see is None else [resolve(t) for t in many(see)]
    except Exception:
        targets = []  # the graph reports a reference that does not resolve
    for target in targets:
        if not isinstance(target, KnowledgeObject):
            found.append(
                f"{field}.see: holds {_held(target)}, which cannot be cited: name an object"
            )
    return found


def _held(value) -> str:
    return (
        type(value).__name__
        if isinstance(value, (Element, KnowledgeObject))
        else "a plain value"
    )


def _reason(names: dict, reason) -> str:
    value = resolve(reason)
    if isinstance(value, KnowledgeObject) and value in names:
        return names[value]
    return str(value)


def _more(item, indent) -> list[str]:
    return [f"{indent}- {m}" for m in item.more]
