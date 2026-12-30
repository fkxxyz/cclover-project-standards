"""The statements an object is written in, each rendering its own run in a guide and showing itself."""

import dataclasses
from pathlib import Path
import re
from typing import ClassVar

from .element import Element, cite_all, more_lines, reason_label
from .files import project_files, read_source
from .model import RESTS_ON, TRACE, KnowledgeObject, say
from .runtime import ROOT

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
class Source(Element):
    """A verified reference to a project file (optionally naming a symbol inside it) or a non-empty directory."""

    relations: ClassVar[dict] = {"see": TRACE}
    path: str
    role: str = ""
    symbol: str = ""
    see: object = None

    def norm_path(self) -> str:
        return self.path.strip().removeprefix("./").rstrip("/")

    def label(self) -> str:
        return f"`{self.path}` (`{self.symbol}`)" if self.symbol else f"`{self.path}`"

    def cite(self, whole) -> str:
        return self.label()

    def shown(self, names):
        head = f"{self.path} ({self.symbol})" if self.symbol else self.path
        return f"{head}: {self.role}" if self.role else head

    def problems(self, field: str, inline: bool = False) -> list[str]:
        norm = self.norm_path()
        if not norm:
            return [f"{field}: path must not be empty"]
        parts = Path(norm).parts
        if Path(norm).is_absolute() or ".." in parts:
            return [f"{field}: path escapes project root: {self.path}"]
        target = ROOT / norm
        if not target.exists():
            return [f"{field}: path does not exist: {self.path}"]
        found = []
        if not inline and not self.role.strip():
            found.append(
                f"{field}: Source in a section needs `role` saying what it holds"
            )
        if target.is_dir():
            if not any(p.startswith(norm + "/") for p in project_files()):
                found.append(f"{field}: directory has no tracked files: {self.path}")
            if self.symbol.strip():
                found.append(
                    f"{field}: symbol `{self.symbol}` cannot be checked on directory `{self.path}`"
                )
        elif target.is_file() and self.symbol.strip():
            text = read_source(norm)
            if not re.search(rf"(?<![\w$]){re.escape(self.symbol)}(?![\w$])", text):
                found.append(f"{field}: `{self.symbol}` is not found in `{self.path}`")
        return found

    @classmethod
    def render_run(cls, run, whole):
        return ["| Code | Role |", "| --- | --- |"] + [
            f"| {s.label()} | {s.role}{cite_all(s.see, whole)} |" for s in run
        ]
