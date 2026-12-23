"""Knowledge objects and the briefing runner (meta-code, version 1).

Copied from the cclover-project-standards skill into a project's `knowledge/` package and never edited there; a change
is made in the skill with a fixture and copied by `meta/update`. Standard library only, Python 3.11 or later.
"""

import dataclasses
import enum
import gc
import importlib
import io
import itertools
import os
import pkgutil
import re
import subprocess
import sys
import threading
import traceback
from abc import ABC, abstractmethod
from collections import deque
from pathlib import Path, PurePosixPath
from typing import ClassVar, cast, dataclass_transform

VERSION = 1
_Problem = str
ROOT = (
    Path(__file__).resolve().parent.parent
)  # the project's root: the directory holding the knowledge package
_PACKAGE = __package__ or ""
_NAMELESS = "(whole system)"
_born = (
    itertools.count()
)  # creation order, which is the order a guide's sections are rendered in
LIMIT = 240  # characters in one string: every string an object holds is one sentence
BRIEFING_RULE = (
    "Never cut its output, or a subcommand's, with `head`, `tail`, `grep`, `sed`, `awk`, `cut`, `less` or any partial read: "
    "a cut leaves no mark, and work from an incomplete map is where a project's loss of control starts."
)  # the one sentence every project's AGENTS.md carries beside the briefing command
_BREAK = re.compile(r"[.!?][\"')\]`*]*\s+[A-Z\"'(`*]")


# --- Relations ---------------------------------------------------------------------------------------------------


class Relation(enum.Enum):
    """How a field refers to the objects it holds. Every field that holds objects declares one, so a check treats a
    reference by its kind, never by its field's name. The kinds are UML's and SysML's, with three departures: SysML's
    allocate is part of RESTS_ON, a category is a TRACE, and APPLIES_TO has no counterpart there.
    """

    COMPOSITION = (
        "composition"  # a part of its whole: UML composition, SysML containment
    )
    USE = "use"  # a module needs another module: UML usage, «use»
    SATISFY = "satisfy"  # the architecture element responsible for meeting a requirement: SysML «satisfy»
    VERIFY = "verify"  # what shows that it holds: SysML «verify»
    APPLIES_TO = (
        "applies to"  # the situation or the user it is for: no UML or SysML counterpart
    )
    RESTS_ON = "rests on"  # when the target changes, this is judged again: UML dependency in its general sense
    TRACE = "trace"  # a citation or a category, which shows only that something uses the target: SysML «trace»


COMPOSITION, USE, SATISFY, VERIFY, APPLIES_TO, RESTS_ON, TRACE = Relation


def _relations(cls) -> dict:
    """The relation each field of a class declares, a subclass's declaration overriding its base's."""
    out: dict = {}
    for c in reversed(cls.__mro__):
        out.update(vars(c).get("relations", {}))
    return out


# --- Objects -----------------------------------------------------------------------------------------------------


@dataclass_transform(eq_default=False, kw_only_default=True)
@dataclasses.dataclass(eq=False, repr=False, kw_only=True)
class KnowledgeObject(ABC):
    """Base of every object. A subclass declares its parameters as annotated fields and is made a dataclass here."""

    question: ClassVar[str] = (
        ""  # what an object of this class answers; printed by `types`
    )
    chapter: ClassVar[tuple[int, ...]] = ()  # the arc42 chapters it answers
    full: ClassVar[bool] = False  # printed in full in the briefing
    collect: ClassVar[bool] = False  # unreferenced is a failure, so it leaves
    acyclic: ClassVar[bool] = (
        False  # a cycle of references through such objects is a failure
    )
    reasoned: ClassVar[str] = (
        ""  # the field holding a rule's or a choice's reason: one that references no object is a failure
    )
    anywhere: ClassVar[bool] = (
        False  # may belong to no module: system-wide by nature, or a pointer its own check guards
    )
    cascades: ClassVar[bool] = (
        True  # whether attaching this object to a whole also binds its parts in `where`
    )
    class_reason: ClassVar[str] = (
        ""  # one sentence: why every object of the class exists, so an instance need not name a reason of its own
    )
    relations: ClassVar[dict] = (
        {}
    )  # field name -> Relation, for every field that holds objects

    summary: str
    text: (
        str | tuple[str, ...]
    ) = ()  # further sentences, for what the summary and the fields cannot say

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        dataclasses.dataclass(cls, eq=False, repr=False, kw_only=True)

    def __post_init__(self):
        frame = sys._getframe(1)
        while frame and (
            frame.f_code.co_filename == "<string>"
            or frame.f_globals.get("__name__") == __name__
        ):
            frame = frame.f_back
        self._home = (
            frame.f_globals.get("__name__", "") if frame else ""
        )  # the module that created it
        self._order = next(_born)

    def check(self) -> list[_Problem]:
        return []

    def warn(self) -> list[_Problem]:
        return []

    def tag(self) -> str:
        """A few words shown after the name on a query line, for what a reader chooses by besides the summary."""
        return ""

    def binding(self) -> list[str]:
        """What a reader about to change the code this object governs must know beyond the summary, printed under its
        line in `where`."""
        return []

    def prose(self) -> list[str]:
        return [self.text] if isinstance(self.text, str) else list(self.text)


# --- Elements: the statements an object is written in -----------------------------------------------------------
# An element is a value inside an object's field, not an object: it has no name of its own and is reached through
# the object holding it. Every string is one sentence; a field that needs several holds a tuple of them. A reason
# (a principle's premise, a point's why, a step's how, a guide's why) may be an object instead, printed as its summary.
# `see` holds
# what the element cites: an object, a tuple of them, or `lambda: module.name` for one defined later, which is how
# two guides cite each other without a circular import.


@dataclasses.dataclass(frozen=True)
class Point:
    """A claim a reader acts on, with the reason that lets them check it."""

    relations: ClassVar[dict] = {"why": RESTS_ON, "see": TRACE}
    claim: str
    why: str | KnowledgeObject = ""
    more: tuple = ()
    see: object = None


@dataclasses.dataclass(frozen=True)
class Step:
    """One action in an order that matters, with how to do it."""

    relations: ClassVar[dict] = {"how": RESTS_ON, "see": TRACE}
    do: str
    how: str | KnowledgeObject = ""
    more: tuple = ()
    see: object = None


@dataclasses.dataclass(frozen=True)
class Case:
    """What to do in one situation: a row of a when-then table."""

    relations: ClassVar[dict] = {"see": TRACE}
    when: str
    do: str
    see: object = None


@dataclasses.dataclass(frozen=True)
class Question:
    """A question the reader answers about their own work."""

    relations: ClassVar[dict] = {"see": TRACE}
    ask: str
    more: tuple = ()
    see: object = None


@dataclasses.dataclass(frozen=True)
class Rejected:
    """An option weighed and not taken, with why: a row of a rejected-options table."""

    relations: ClassVar[dict] = {"see": TRACE}
    option: str
    why: str
    see: object = None


@dataclasses.dataclass(frozen=True)
class Measure:
    """One measured value, with its unit and how it was measured: a row of a measurements table."""

    relations: ClassVar[dict] = {"see": TRACE}
    what: str
    value: object  # a number, or a string when the value is not one number
    unit: str = ""
    method: str = ""
    see: object = None


@dataclasses.dataclass(frozen=True)
class Principle:
    """A claim argued, not listed: `because` is the chain of premises that makes it hold, each following from the ones
    before, and `so` is what follows from it for the reader's action."""

    relations: ClassVar[dict] = {"because": RESTS_ON, "see": TRACE}
    claim: str
    because: tuple = ()
    so: tuple = ()
    see: object = None


@dataclasses.dataclass(frozen=True)
class Command:
    """A shell command, written as it is run: a run of them is one code block."""

    line: str


@dataclasses.dataclass(frozen=True)
class Code:
    """A block of code in its own language, written as the reader would write it: each element is one fenced block."""

    language: str
    lines: tuple


@dataclasses.dataclass(frozen=True)
class Oversize:
    """A file's size debt: the Debt that carries it, and the exact line count carried."""

    relations: ClassVar[dict] = {"debt": RESTS_ON}
    debt: object
    lines: int


@dataclasses.dataclass(frozen=True)
class Unknown:
    """A reason not yet known: satisfies `because` while warning in every briefing until replaced or removed."""

    note: str = ""


_ELEMENTS = (
    Point,
    Step,
    Case,
    Question,
    Rejected,
    Measure,
    Principle,
    Command,
    Code,
    Oversize,
    Unknown,
)


def _sentences(value, field: str):
    """Every string in a field, with the path that names it, skipping the objects it references."""
    if isinstance(value, str):
        yield field, value
    elif isinstance(value, (list, tuple)):
        for i, item in enumerate(value):
            yield from _sentences(item, f"{field}[{i}]")
    elif dataclasses.is_dataclass(value) and not isinstance(
        value, (type, KnowledgeObject)
    ):
        for f in dataclasses.fields(value):
            yield from _sentences(getattr(value, f.name), f"{field}.{f.name}")


def _sentence_problems(obj) -> list[_Problem]:
    found = []
    values = [(f.name, getattr(obj, f.name)) for f in dataclasses.fields(obj)]
    values.append(("class_reason", type(obj).class_reason))
    for name, value in values:
        for field, text in _sentences(value, name):
            if "\n" in text:
                found.append(
                    f"{field}: holds a line break; make it a tuple of sentences"
                )
            elif len(text) > LIMIT:
                found.append(
                    f"{field}: {len(text)} characters, over {LIMIT}; say less, or make it a tuple of sentences"
                )
            elif _BREAK.search(text):
                found.append(
                    f"{field}: holds more than one sentence; make it a tuple of sentences"
                )
    return found


@dataclasses.dataclass(eq=False, repr=False, kw_only=True)
class CodeObject(KnowledgeObject):
    """An object that describes code: it cannot be created until its class says how it is checked against the code."""

    @abstractmethod
    def check(self) -> list[_Problem]: ...


# --- Requirements: what the product must do or be, and for whom, never how ---------------------------------------
# Only what still holds a month later: no status, priority, task, or test result. Whether a criterion is met is derived
# from the tests it names, never stored. A requirement may reference only requirements, facts, and terms; the
# architecture references requirements, never the reverse.


class Premise(KnowledgeObject):
    """What the architecture and the guides rest on: a requirement or a fact."""

    provisional: bool = (
        False  # inferred by an agent and not yet confirmed by the user: warned in every briefing
    )

    def warn(self):
        return (
            ["provisional: inferred by an agent, not yet confirmed by the user"]
            if self.provisional
            else []
        )


class Need(Premise):
    """Base of the requirement layer."""

    chapter = (1,)


class Problem(Need):
    question = "What goes wrong without the product?"


class Goal(Need):
    question = "What must the product achieve, and for whom?"
    full = True
    relations = {"solves": RESTS_ON}
    solves: tuple = ()  # the problems it answers
    metrics: tuple = ()  # sentences: how one tells it is achieved

    def prose(self):
        return super().prose() + [f"Achieved when: {m}" for m in self.metrics]


class User(Need):
    question = "Who uses the product from outside it, never someone who builds or maintains it?"
    collect = True  # a user no story serves leaves


class Agent(Need):
    question = "Which agent role operates the product on a user's behalf, never one that builds or maintains it?"
    collect = True  # an agent no story or circumstance uses leaves
    relations = {"acts_for": APPLIES_TO}
    acts_for: "User | tuple"
    excludes: tuple = ()  # sentences: what this agent role deliberately does not do

    def check(self):
        acts = [u for u in _many(self.acts_for) if u is not None]
        return (
            [] if acts else ["acts_for is empty: an agent acts for at least one user"]
        )

    def binding(self):
        return [f"excludes: {e}" for e in self.excludes]


class Circumstance(Need):
    question = (
        "What holds of a user's or agent's situation that the product must work within?"
    )
    relations = {"user": APPLIES_TO, "agent": APPLIES_TO}
    user: "User | tuple | None" = None
    agent: "Agent | tuple | None" = None

    def check(self):
        users = [u for u in _many(self.user) if u is not None]
        agents = [a for a in _many(self.agent) if a is not None]
        found = []
        if not users and not agents:
            found.append(
                "user and agent are both empty: name who this circumstance applies to"
            )
        found += [
            f"user holds {type(u).__name__}, not User"
            for u in users
            if isinstance(u, (Situation, Agent))
        ]
        found += [
            f"agent holds {type(a).__name__}, not Agent"
            for a in agents
            if isinstance(a, (Situation, User))
        ]
        return found


class Situation(Need):
    question = "In which situation does a user come to the product?"
    collect = True  # a situation no story happens in leaves


class QualityKind(enum.Enum):
    PERF = "performance"
    SEC = "security"
    REL = "reliability"
    SCALE = "scalability"
    UX = "usability"
    MAINT = "maintainability"
    PORT = "portability"
    OPS = "operability"


class Quality(Need):
    question = "Which quality is required, and by what measurable target?"
    chapter = (1, 10)
    acyclic = True
    relations = {"refines": RESTS_ON}
    kind: "QualityKind | None" = None
    target: str = ""  # measurable; without one it is warned
    tests: tuple = ()
    refines: "Goal | Quality | None" = (
        None  # the broader need this one is one dimension of, so each dimension carries its own target
    )

    def tag(self) -> str:
        return self.kind.name if self.kind else ""

    def warn(self):
        return super().warn() + (
            ["has no measurable target"] if not self.target else []
        )


class Feature(Need):
    question = "Which capability does the product offer, and where does it stop?"
    acyclic = True
    relations = {"parent": COMPOSITION, "serves": RESTS_ON, "qualities": RESTS_ON}
    parent: "Feature | None" = (
        None  # a feature without one is top-level and serves a goal
    )
    serves: tuple = ()  # goals
    qualities: (
        tuple
    ) = ()  # the qualities that cut across it, referenced rather than restated
    excludes: tuple = ()  # sentences: what it deliberately does not do

    def binding(self):
        return [f"excludes: {e}" for e in self.excludes]


class Story(Need):
    question = "Which user or agent, in which situation, wants to do what, and why?"
    relations = {
        "of": COMPOSITION,
        "user": APPLIES_TO,
        "agent": APPLIES_TO,
        "situation": APPLIES_TO,
    }
    of: Feature
    want: str
    so_that: str  # the reason: where the wording of what rests on it comes from
    user: "User | tuple | None" = None
    agent: "Agent | tuple | None" = None
    situation: "Situation | None" = None

    def check(self):
        users = [u for u in _many(self.user) if u is not None]
        agents = [a for a in _many(self.agent) if a is not None]
        found = []
        if not users and not agents:
            found.append("user and agent are both empty: name who operates this story")
        found += [
            f"user holds {type(u).__name__}, not User"
            for u in users
            if isinstance(u, (Situation, Agent))
        ]
        found += [
            f"agent holds {type(a).__name__}, not Agent"
            for a in agents
            if isinstance(a, (Situation, User))
        ]
        if users and agents:
            user_set = {u for u in users if isinstance(u, User)}
            if user_set:
                for a in agents:
                    if isinstance(a, Agent) and not (set(_many(a.acts_for)) & user_set):
                        found.append(
                            f"agent {a.summary!r} acts for none of the story's users"
                        )
        return found

    def binding(self):
        return [f"wants: {self.want}", f"so that: {self.so_that}"]


def _check_tests(tests: tuple, *, require_name: bool = False) -> list[_Problem]:
    found = []
    for test in tests:
        path, sep, name = test.partition("::")
        file = ROOT / path
        if sep:
            if not name:
                found.append(f"test {test} is not written path::name")
            elif not file.is_file():
                found.append(f"test {test}: no file {path}")
            elif name not in file.read_text(encoding="utf-8"):
                found.append(f"test {test}: {path} does not contain {name}")
        elif require_name:
            found.append(f"test {test} is not written path::name")
        elif not file.is_file():
            found.append(f"test {test}: no file {path}")
    return found


class Criterion(Need):
    """An observable condition that a story is met. Whether it is met is never stored: a test it names exists, or a
    person checks it as `manual` says, or it is a gap. A test is named `path::name`; by default the file must exist and
    contain the name, and a project overrides `check` for a stricter test."""

    question = "How does one observe that a story is met?"
    relations = {"of": COMPOSITION}
    of: "Story | None" = None  # only a provisional criterion may belong to no story yet
    tests: tuple = ()
    manual: str = ""  # one sentence: how a person checks it, when no test can

    def check(self):
        return _check_tests(self.tests, require_name=True)

    def tag(self):
        n = len(self.tests)
        return f"{n} test{'s' * (n != 1)}" if n else "manual" if self.manual else "gap"

    def warn(self):
        out = super().warn()
        if self.of is None and self.provisional:
            out.append("belongs to no story yet")
        if not self.tests and not self.manual:
            out.append("a gap: no test or manual check verifies it")
        return out


class Fact(Premise):
    """An observation about the world that the method rests on: neither what the user wants nor how the product works."""

    question = "What holds of the world that the method rests on?"
    collect = True
    relations = {"evidence": VERIFY}
    evidence: tuple = ()


class Constraint(KnowledgeObject):
    question = "What may the design not choose freely, and why?"
    chapter = (2,)
    collect = True  # a constraint nothing rests on constrains nothing
    reasoned = "because"
    anywhere = True
    relations = {"because": RESTS_ON}
    because: tuple
    tests: tuple = ()


class Actor(CodeObject):
    question = "Who or what outside the system exchanges information with it, never those who build or maintain it?"
    chapter = (3,)
    relations = {"uses": RESTS_ON}
    uses: tuple = ()


class Strategy(KnowledgeObject):
    question = "Which fundamental approach shapes the system, and what does it rest on?"
    chapter = (4,)
    collect = True  # a strategy nothing rests on shapes nothing
    reasoned = "because"
    anywhere = True
    relations = {"because": RESTS_ON}
    because: tuple


class Module(CodeObject):
    question = "What is this part of the system responsible for? (the summary)"
    chapter = (5,)
    acyclic = True  # `depends_on` cannot loop
    relations = {
        "parent": COMPOSITION,
        "depends_on": USE,
        "because": RESTS_ON,
        "satisfies": SATISFY,
    }
    parent: "Module | None" = (
        None  # the part of which this one is a part; a module without one is an area
    )
    depends_on: (
        tuple
    ) = ()  # the modules this one needs, never its own whole or its own parts
    because: tuple = ()  # the decisions that shape it and the concepts it follows
    satisfies: (
        tuple
    ) = ()  # the features, stories or qualities it is responsible for meeting; their criteria say if they are met

    def owns(self, path: str) -> int:
        """How specifically this module claims a project-relative path: 0 when it does not, otherwise a longer claim is more
        specific. A class that names paths overrides this; `where` answers with the module that claims a path most.
        """
        return 0


class Scenario(KnowledgeObject):
    question = "How do the parts interact at runtime in an important case?"
    chapter = (6,)
    relations = {"involves": RESTS_ON, "serves": RESTS_ON}
    involves: tuple
    serves: (
        tuple
    ) = ()  # goals, features, stories, or qualities this runtime interaction exists for
    tests: tuple = ()


class Node(KnowledgeObject):
    question = "What role does a machine play when the system is deployed? (bound values stay in Environment)"
    chapter = (7,)
    relations = {"runs": RESTS_ON}
    runs: tuple = ()


class Concept(KnowledgeObject):
    question = "Which practice do many modules follow, and what does it require?"
    chapter = (8,)
    collect = True  # a rule no module follows leaves; a module follows one by naming it in `because`
    reasoned = "because"
    relations = {"because": RESTS_ON}
    rule: str
    because: tuple
    tests: tuple = ()

    def prose(self):
        return [self.rule] + super().prose()

    def binding(self):
        return [self.rule]


class Decision(KnowledgeObject):
    question = "What was chosen, among which options, and because of which premises?"
    chapter = (9,)
    collect = True
    acyclic = True
    reasoned = "because"
    relations = {"because": RESTS_ON, "options": TRACE}
    because: tuple
    options: tuple
    tests: tuple = ()

    def binding(self):
        rejected = [
            (
                o
                if isinstance(o, str)
                else f"{o.option} ({o.why})" if isinstance(o, Rejected) else o.summary
            )
            for o in self.options
        ]
        return [f"rejected: {'; '.join(rejected)}"] if rejected else []


class Debt(KnowledgeObject):
    question = "What known cost is carried, and when is it worth paying?"
    chapter = (11,)
    cascades = False
    relations = {"concerns": RESTS_ON}
    concerns: tuple


class Term(KnowledgeObject):
    question = "What does a word mean in this project?"
    chapter = (12,)
    anywhere = True


class Evidence(KnowledgeObject):
    question = "What measurement or finding supports a decision?"
    collect = True
    acyclic = True
    cascades = False
    material: str  # a path under the project root; the entry's own directory, named like the file, is covered with it

    def check(self):
        return _exists(self.material)


class GovernanceKind(enum.Enum):
    LAYOUT = "layout"
    WORKFLOW = "workflow"
    KNOWLEDGE = "knowledge"


class Rule(CodeObject):
    question = "Which property of the whole project holds, and how is it checked?"
    reasoned = "because"
    anywhere = True
    class_kind: ClassVar["GovernanceKind | None"] = None
    relations = {"because": RESTS_ON}
    kind: "GovernanceKind | None" = None
    because: tuple = ()  # empty when the class gives the reason
    tests: tuple = ()

    def tag(self) -> str:
        k = self.kind or type(self).class_kind
        return k.name if k else ""

    def binding(self):
        return [f"Why: {self.class_reason}"] if self.class_reason else []


class Standard(KnowledgeObject):
    question = "What must every session know or do, whatever its task?"
    full = True
    reasoned = "because"
    anywhere = True
    relations = {"because": RESTS_ON}
    rule: str
    because: tuple
    kind: "GovernanceKind | None" = None

    def tag(self) -> str:
        return self.kind.name if self.kind else ""

    def prose(self):
        return [self.rule] + super().prose()


class Placement(CodeObject):
    question = (
        "Where does a kind of file or artifact belong in this repository, and why?"
    )
    reasoned = "because"
    anywhere = True
    relations = {"because": RESTS_ON}
    path: str
    because: tuple
    rule: str = ""
    optional: bool = False

    def tag(self) -> str:
        return self.path

    def prose(self):
        return ([self.rule] if self.rule else []) + super().prose()

    def check(self):
        p = self.path.strip()
        if not p or p.startswith("/") or ".." in PurePosixPath(p).parts:
            return [f"invalid placement path: {self.path}"]
        if self.optional:
            return []
        base_parts = []
        for part in PurePosixPath(p).parts:
            if any(c in part for c in "*?["):
                break
            base_parts.append(part)
        base = "/".join(base_parts)
        if base and not (ROOT / base).exists():
            return [f"path does not exist: {self.path}"]
        return []


class Document(CodeObject):
    question = "What prose lives in a file, and when should it be read?"
    anywhere = (
        True  # a registered file, guarded by its check and by EveryFileIsDocument
    )
    relations = {"when": APPLIES_TO, "because": RESTS_ON}
    path: str  # under the project root
    when: object  # the situations it is read in, one or a tuple, each a Situation or, before requirements exist, a sentence
    because: (
        object
    ) = ()  # Decision (human/external-tool entrypoint or manual) or Debt (unmigrated prose)
    unmigrated: tuple[
        int, ...
    ] = ()  # arc42 chapters whose prose this still holds and which are to become objects

    def check(self):
        found = _exists(self.path)
        reasons = [_resolve(b) for b in _many(self.because)]
        if not any(isinstance(r, (Decision, Debt)) for r in reasons):
            found.append(
                f"{self.path}: requires a Decision or Debt in `because` explaining why it stays hand-written prose"
            )
        elif self.unmigrated and not any(isinstance(r, Debt) for r in reasons):
            found.append(
                f"{self.path}: unmigrated Document must reference a Debt in `because`"
            )
        return found

    def warn(self):
        """Hand-written prose is a standing exception: it warns until a Decision that only this document rests on says why."""
        reasons = [_resolve(b) for b in _many(self.because)]
        is_debt = any(isinstance(r, Debt) for r in reasons)
        if not self.unmigrated and not is_debt:
            return self._shared_reason(reasons)
        path = ROOT / self.path
        if not path.exists():
            return []
        files = len(list(path.rglob("*.md"))) if path.is_dir() else 1
        if self.unmigrated:
            chapters = ", ".join(map(str, self.unmigrated))
            return [
                f"{files} file{'s' * (files != 1)} still {'hold' if files != 1 else 'holds'} the prose of arc42 chapter {chapters}, to become objects"
            ]
        return [
            f"{files} Debt-backed document{'s' * (files != 1)} at {self.path}, to become objects or retire"
        ]

    def _shared_reason(self, reasons) -> list[_Problem]:
        """The warning for a document whose every Decision also excuses another document, which excuses neither."""
        decisions = [r for r in reasons if isinstance(r, Decision)]
        others = [
            [_resolve(b) for b in _many(o.because)]
            for o in objects()
            if isinstance(o, Document) and o is not self
        ]
        shared = [d for d in decisions if any(d in rs for rs in others)]
        if len(shared) < len(decisions) or not decisions:
            return []
        names = _current.name_of if _current else {}
        return [
            f"{self.path}: hand-written prose whose reason ({', '.join(names.get(d, '?') for d in shared)}) is shared with another document, so it excuses neither: give it a Decision only it rests on, or turn it into objects"
        ]


class Generated(CodeObject):
    """A tracked file rendered from objects. The objects are the source; the file is checked to be their rendering."""

    question = "Which tracked file is rendered from objects?"
    reasoned = "when"  # a file exists for the situations it is read in
    anywhere = True
    relations = {"when": APPLIES_TO}
    path: str  # under the project root
    when: object  # one Situation or a tuple of them: where a framework loads it or a person reads it

    @abstractmethod
    def render(self) -> str: ...

    def check(self):
        cmd = _runner()
        file = ROOT / self.path
        if not file.exists():
            return [f"{self.path} is missing: run `{cmd} render`"]
        if file.read_text(encoding="utf-8") != self.render():
            return [
                f"{self.path} differs from its objects: edit the objects, then run `{cmd} render`"
            ]
        return []


def _compose(whole) -> str:
    """A guide's or a page's Markdown: its title, its summary and why, then its sections in the order they were created."""
    front = [f"{key}: {value}" for key, value in getattr(whole, "front", ())]
    out = (["---", *front, "---", ""] if front else []) + [f"# {whole.title}", ""]
    out += (
        ["Read when: " + " ".join(map(_say, _many(whole.when))), ""]
        if isinstance(whole, Guide)
        else []
    )
    out += [" ".join(map(_say, (whole.summary,) + tuple(whole.why)))]
    for section in _parts(whole):
        out += section.lines(whole, 2)
    return "\n".join(out) + "\n"


class Guide(KnowledgeObject):
    """Guidance for one moment of a task. Only agents read it, so it is never a file: `guide <name>` prints it, the name
    being the last part of its own. The summary says what it holds and `when` the situations it serves; its sections are
    the Section objects whose `of` is this guide."""

    question = "What must an agent do at one moment of a task, and why?"
    reasoned = "when"  # a guide exists for the situations it serves
    anywhere = True
    relations = {"when": APPLIES_TO, "why": RESTS_ON}
    title: str
    when: object  # one Situation or a tuple of them
    why: tuple = ()  # why the guidance exists, printed under the title

    def markdown(self) -> str:
        return _compose(self)


class Page(Generated):
    """A tracked file composed of sections like a guide, for a reader that cannot run a command: a framework that loads
    it by its path, or a person."""

    question = (
        "Which file does a framework load or a person read, and what does it say?"
    )
    title: str
    why: tuple = ()
    relations = {"why": RESTS_ON}
    front: (
        tuple
    ) = ()  # (key, value) pairs written as YAML front matter, such as a skill's name and description

    def render(self) -> str:
        return _compose(self)


class Section(KnowledgeObject):
    """A part of a guide, or of another section. The summary is its heading."""

    question = "Which part of a guide is this, and what does it hold?"
    relations = {
        "of": COMPOSITION,
        "items": TRACE,
    }  # an element among the items refers by its own fields' relations
    of: "Guide | Page | Section"
    items: (
        tuple
    ) = ()  # sentences and elements, rendered in order: runs of one kind form a paragraph, list or table

    def whole(self) -> "Guide | Page":
        return self.of if isinstance(self.of, (Guide, Page)) else self.of.whole()

    def lines(self, whole, level: int) -> list[str]:
        out = ["", f"{'#' * level} {self.summary}"]
        for kind, run in itertools.groupby(map(_resolve, self.items), _kind):
            out.append("")
            out += _render_run(kind, list(run), whole)
        for section in _parts(self):
            out += section.lines(whole, level + 1)
        return out


class Anchor(CodeObject):
    """A heading, or the bold opening of a paragraph, in a file written by hand: what an object cites there. A leading
    number such as `2. ` is not part of the summary."""

    question = "Which place in a hand-written file is cited?"
    collect = True  # an anchor nothing cites leaves
    anywhere = True
    file: str  # under the project root; the summary is the heading or the paragraph's opening words

    def check(self):
        file = ROOT / self.file
        if not file.exists():
            return [f"path does not exist: {self.file}"]
        start = re.compile(rf"^(#+ |\*\*)(\d+\. )?{re.escape(self.summary)}", re.M)
        return (
            []
            if start.search(file.read_text(encoding="utf-8"))
            else [f'{self.file} has no heading "{self.summary}"']
        )


def _parts(whole) -> list:
    return sorted(
        (o for o in objects() if isinstance(o, Section) and o.of is whole),
        key=lambda o: o._order,
    )


def _resolve(value):
    return (
        value()
        if callable(value) and not isinstance(value, (type, KnowledgeObject))
        else value
    )


def _kind(item):
    return Route if isinstance(item, (Guide, Document)) else type(item)


class Route:
    """The kind of a guide or a document placed among a section's items: a run of them is a table of what to read when."""


def _standards_dir() -> Path | None:
    """The installed standards skill, whose guides every project reads at the moments of a task, or None.

    `CCLOVER_STANDARDS`, when set, names it and nothing else is tried, so a test can pin the answer.
    """
    named = os.environ.get("CCLOVER_STANDARDS")
    homes = (
        [Path(named)]
        if named is not None
        else [
            Path.home() / agent / "skills" / "cclover-project-standards"
            for agent in (".agents", ".claude")
        ]
    )
    return next(
        (
            home
            for home in homes
            if (home / "knowledge" / "_meta.py").is_file()
            and home.resolve() != ROOT.resolve()
        ),
        None,
    )


def _short(guide: Guide) -> str:
    return _current.name_of[guide].rsplit(".", 1)[-1] if _current else guide.title


def _many(value) -> tuple:
    """A field that holds one item or a tuple of them, as a tuple."""
    return tuple(value) if isinstance(value, (tuple, list)) else (value,)


def _say(reason) -> str:
    """A reason as a sentence: a string as written, an object as its summary, which is how a guide's wording rests on a
    requirement or a fact instead of restating it."""
    return (
        reason
        if isinstance(reason, str)
        else cast(KnowledgeObject, _resolve(reason)).summary
    )


def _cite(see, whole) -> str:
    if see is None:
        return ""
    cites = []
    for target in map(_resolve, _many(_resolve(see))):
        if isinstance(target, Section):
            home = target.whole()
            where = (
                f"`guide {_short(home)}`"
                if isinstance(home, Guide)
                else f"`{home.path}`"
            )
            cites.append(
                f'"{target.summary}"'
                if home is whole
                else f'{where}, "{target.summary}"'
            )
        elif isinstance(target, Guide):
            cites.append(f"`guide {_short(target)}`")
        elif isinstance(target, (Generated, Document)):
            cites.append(f"`{target.path}`")
        elif isinstance(target, Anchor):
            cites.append(f'`{target.file}`, "{target.summary}"')
        else:
            cites.append(
                f"`{_current.name_of[target]}`"
                if _current
                else cast(KnowledgeObject, target).summary
            )
    return f" ({'; '.join(cites)})"


def _render_run(kind, run, whole) -> list[str]:
    def more(item, indent):
        return [f"{indent}- {m}" for m in item.more]

    if kind is str:
        return [" ".join(run)]
    out = []
    if kind is Command:
        return ["```bash", *(c.line for c in run), "```"]
    if kind is Code:
        for n, code in enumerate(run):
            out += ([""] if n else []) + [f"```{code.language}", *code.lines, "```"]
        return out
    if kind is Principle:
        for n, p in enumerate(run):
            out += ([""] if n else []) + [f"**{p.claim}**{_cite(p.see, whole)}"]
            premises = [_say(b) for b in p.because]
            out += (
                (["", "Because:"] + [f"{i}. {b}" for i, b in enumerate(premises, 1)])
                if premises
                else []
            )
            out += (["", "So:"] + [f"- {c}" for c in p.so]) if p.so else []
        return out
    if kind is Route:
        rows = (
            {}
        )  # one row per situation, in the order the run first reaches it, naming everything read in it
        for r in run:
            for w in map(_resolve, _many(r.when)):
                rows.setdefault(w, []).append(
                    f"`guide {_short(r)}`" if isinstance(r, Guide) else f"`{r.path}`"
                )
        out += ["| When | Read |", "| --- | --- |"] + [
            f"| {_say(w)} | {', '.join(reads)} |" for w, reads in rows.items()
        ]
    if kind is Case:
        out += ["| When | Do |", "| --- | --- |"]
        out += [f"| {c.when} | {c.do}{_cite(c.see, whole)} |" for c in run]
    elif kind is Rejected:
        out += ["| Rejected | Why not |", "| --- | --- |"]
        out += [f"| {r.option} | {r.why}{_cite(r.see, whole)} |" for r in run]
    elif kind is Measure:
        out += ["| Measured | Value | How |", "| --- | --- | --- |"]
        out += [
            f"| {m.what} | {m.value}{' ' + m.unit if m.unit else ''} | {m.method}{_cite(m.see, whole)} |"
            for m in run
        ]
    for n, item in enumerate(run, 1):
        if kind is Point:
            out.append(
                f"- **{item.claim}**{' ' + _say(item.why) if item.why else ''}{_cite(item.see, whole)}"
            )
            out += more(item, "  ")
        elif kind is Step:
            out.append(
                f"{n}. **{item.do}**{' ' + _say(item.how) if item.how else ''}{_cite(item.see, whole)}"
            )
            out += more(item, "   ")
        elif kind is Question:
            out.append(f"- {item.ask}{_cite(item.see, whole)}")
            out += more(item, "  ")
    return out


class EveryFileIsDocument(Rule):
    """Every tracked or unignored file matching `glob` is a `Generated` or `Document` object unless whitelisted
    with a `Decision` or `Debt`."""

    class_reason = "A Markdown file no object names is prose nothing checks, so it drifts from the code while later sessions trust it."

    relations = {"because": RESTS_ON, "whitelist": RESTS_ON}
    glob: "str | tuple[str, ...]" = "**/*.md"
    whitelist: dict = dataclasses.field(default_factory=dict)

    def _candidates(self) -> list[str]:
        exact, prefixes = _known_documents()
        globs = _many(self.glob)
        return [
            p
            for p in _project_files()
            if any(_glob_match(p, g) for g in globs)
            and p not in exact
            and not any(p.startswith(pre) for pre in prefixes)
        ]

    def check(self):
        candidates = self._candidates()
        found, exempt = _validate_whitelist(set(candidates), self.whitelist)
        loose = [p for p in candidates if p not in exempt]
        if loose:
            label = ", ".join(_many(self.glob))
            noun = "file matches" if len(loose) == 1 else "files match"
            found.append(
                f"{len(loose)} {noun} {label} and no Document or Generated names them, first: {', '.join(loose[:3])}"
            )
        return found

    def warn(self):
        debt_items = [
            p
            for p in self._candidates()
            if any(
                _whitelist_hit(p, target) and isinstance(_resolve(reason), Debt)
                for target, reason in self.whitelist.items()
            )
        ]
        if not debt_items:
            return []
        noun = "document" if len(debt_items) == 1 else "documents"
        return [
            f"{len(debt_items)} Debt-whitelisted {noun}, first: {', '.join(debt_items[:3])}"
        ]


_TESTED = (Criterion, Quality, Constraint, Scenario, Concept, Decision, Rule)


class EveryTestIsReferenced(Rule):
    """Every test file matching `glob` (relative to the root, outside `unmigrated` prefixes) is named in `tests` on a
    verifiable claim object, and every `tests` path matches a declared test rule's `glob`.
    """

    class_reason = "A test that proves no stated claim cannot leave with a claim, so tests only accumulate and nothing says what each one guards."
    class_kind = GovernanceKind.WORKFLOW
    glob: str
    unmigrated: (
        tuple
    ) = ()  # directory or path prefixes whose unreferenced test files are warned until migrated

    def _matches(self) -> set[str]:
        return {
            p.relative_to(ROOT).as_posix() for p in ROOT.glob(self.glob) if p.is_file()
        }

    def _under_unmigrated(self, path: str) -> bool:
        return any(
            path == p or path.startswith(p.rstrip("/") + "/") for p in self.unmigrated
        )

    def check(self):
        named = {
            Path(t.partition("::")[0]).as_posix()
            for o in objects()
            if isinstance(o, _TESTED)
            for t in getattr(o, "tests", ())
        }
        loose = sorted(
            p
            for p in self._matches()
            if p not in named and not self._under_unmigrated(p)
        )
        found = (
            [
                f"{len(loose)} test files match {self.glob} and no claim names them, first: {', '.join(loose[:3])}"
            ]
            if loose
            else []
        )
        rules = [o for o in objects() if isinstance(o, EveryTestIsReferenced)]
        if rules and rules[0] is self:
            allowed = set().union(*(r._matches() for r in rules))
            for o in objects():
                if isinstance(o, _TESTED):
                    for t in getattr(o, "tests", ()):
                        path = Path(t.partition("::")[0]).as_posix()
                        if (ROOT / path).is_file() and path not in allowed:
                            found.append(
                                f"test {t} does not match any EveryTestIsReferenced glob"
                            )
        return found

    def warn(self):
        if not self.unmigrated:
            return []
        named = {
            Path(t.partition("::")[0]).as_posix()
            for o in objects()
            if isinstance(o, _TESTED)
            for t in getattr(o, "tests", ())
        }
        legacy = [
            p for p in self._matches() if p not in named and self._under_unmigrated(p)
        ]
        if not legacy:
            return []
        n = len(legacy)
        return [
            f"{n} test file{'s' * (n != 1)} under unmigrated still {'lack' if n != 1 else 'lacks'} a claim"
        ]


def _glob_match(path: str, pattern: str) -> bool:
    pat = pattern.strip("/")
    if pat.endswith("/**"):
        base = pat[:-3]
        return path == base or path.startswith(base + "/")
    parts = pat.split("/")
    rx = []
    for i, part in enumerate(parts):
        if part == "**":
            rx.append(r".*" if i == len(parts) - 1 else r"(?:.+/)?")
        else:
            seg = "".join(
                "[^/]*" if c == "*" else "[^/]" if c == "?" else re.escape(c)
                for c in part
            )
            rx.append(seg + ("/" if i < len(parts) - 1 else ""))
    return re.fullmatch("".join(rx), path) is not None


_run_cache: "dict | None" = (
    None  # per-run scan cache, populated and cleared inside `_evaluate`
)


def _project_files() -> list[str]:
    """Tracked and unignored project files relative to ROOT, using `git ls-files` when inside a Git repository."""
    cache = _run_cache
    if cache is not None and "files" in cache:
        return cache["files"]
    files = None
    if (ROOT / ".git").exists() or subprocess.run(
        ["git", "rev-parse", "--is-inside-work-tree"],
        cwd=ROOT,
        capture_output=True,
        text=True,
    ).returncode == 0:
        done = subprocess.run(
            ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
            cwd=ROOT,
            capture_output=True,
        )
        if done.returncode == 0:
            raw = done.stdout.decode("utf-8", errors="surrogateescape").split("\0")
            files = sorted(p for p in raw if p and (ROOT / p).is_file())
    if files is None:
        files = []
        for dirpath, dirnames, filenames in os.walk(ROOT):
            dirnames[:] = sorted(
                d for d in dirnames if not d.startswith(".") and d != "__pycache__"
            )
            rel_dir = Path(dirpath).relative_to(ROOT)
            for name in sorted(filenames):
                if name.startswith("."):
                    continue
                rel = (rel_dir / name).as_posix() if rel_dir != Path(".") else name
                if (ROOT / rel).is_file():
                    files.append(rel)
    if cache is not None:
        cache["files"] = files
    return files


def _known_documents() -> tuple[set[str], list[str]]:
    exact: set[str] = set()
    prefixes: list[str] = []
    for o in objects():
        if isinstance(o, Generated):
            exact.add(Path(o.path).as_posix())
        elif isinstance(o, Document):
            norm = Path(o.path).as_posix().rstrip("/")
            exact.add(norm)
            if norm:
                prefixes.append(norm + "/")
        elif isinstance(o, Evidence):
            material = Path(o.material)
            exact.add(material.as_posix())
            # the entry's own directory: beside `topic.md` the directory `topic/`, around `topic/README.md` that directory
            home = (
                material.parent
                if material.name == "README.md"
                else material.with_suffix("")
            )
            prefixes.append(home.as_posix() + "/")
    return exact, prefixes


def _whitelist_hit(path: str, target: str) -> bool:
    if any(c in target for c in "*?["):
        return _glob_match(path, target)
    return path == target


def _validate_whitelist(
    active: set[str], whitelist: dict
) -> tuple[list[_Problem], set[str]]:
    found = []
    valid_exempt: set[str] = set()
    for target, reason in sorted(whitelist.items()):
        resolved = _resolve(reason)
        if not isinstance(resolved, (Decision, Debt)):
            found.append(f"whitelist for {target} must reference a Decision or Debt")
            continue
        matched = {p for p in active if _whitelist_hit(p, target)}
        if not matched:
            found.append(f"whitelist for {target} is stale")
        else:
            valid_exempt |= matched
    return found, valid_exempt


def _check_limit(
    hits: list[tuple[str, int]], max_limit: "int | None", whitelist: dict, over_msg
) -> list[_Problem]:
    found, valid_exempt = _validate_whitelist({target for target, _ in hits}, whitelist)
    if max_limit is not None:
        over = sorted(
            (
                (target, n)
                for target, n in hits
                if n > max_limit and target not in valid_exempt
            ),
            key=lambda item: (-item[1], item[0]),
        )
        for target, count in over:
            found.append(over_msg(target, count, max_limit))
    return found


def _check_ratchet(
    counts: dict[str, int], warn_lines: int, max_lines: "int | None", whitelist: dict
) -> list[_Problem]:
    """A Decision excuses a file as it stands, while a Debt holds its file at exactly the count it records."""
    carried = {
        t: e
        for t, e in whitelist.items()
        if isinstance(e, Oversize) or isinstance(_resolve(e), Debt)
    }
    long = {
        p
        for p, n in counts.items()
        if n > warn_lines or (max_lines is not None and n > max_lines)
    }
    found, excused = _validate_whitelist(
        long, {t: e for t, e in whitelist.items() if t not in carried}
    )
    for target, entry in sorted(carried.items()):
        n = counts.get(target)
        if isinstance(entry, Oversize) and not isinstance(_resolve(entry.debt), Debt):
            found.append(
                f"whitelist for {target} puts no Debt in Oversize: a Decision excuses a file bare"
            )
        elif n is None:
            if any(c in target for c in "*?"):
                found.append(
                    f"whitelist for {target} is a glob: a Debt entry carries one file"
                )
            else:
                found.append(f"whitelist for {target} is stale")
        elif max_lines is None or n <= max_lines:
            found.append(
                f"{target} has {n} lines, within the maximum: remove its whitelist entry"
            )
        elif not isinstance(entry, Oversize) or type(entry.lines) is not int:
            found.append(
                f"whitelist for {target} must record the lines its Debt carries: Oversize(debt, {n})"
            )
        else:
            excused.add(target)
            if n > entry.lines:
                found.append(
                    f"{target} has {n} lines, over the {entry.lines} its Debt carries: split it by responsibility, do not raise the number"
                )
            elif n < entry.lines:
                found.append(
                    f"{target} has {n} lines, under the {entry.lines} its Debt carries: record {n} so it cannot grow back"
                )
    if max_lines is not None:
        for target, n in sorted(counts.items(), key=lambda item: (-item[1], item[0])):
            if n > max_lines and target not in excused:
                found.append(
                    f"{target} has {n} lines, over {max_lines}: split it, or whitelist it with a Decision that the size is right or as Oversize(debt, {n})"
                )
    return found


def _warn_limit(
    hits: list[tuple[str, int]],
    warn_limit: int,
    max_limit: "int | None",
    whitelist: dict,
    singular: str,
    plural: str,
    unit: str,
) -> list[_Problem]:
    soft = []
    debt_items = []
    for target, count in sorted(hits, key=lambda item: (-item[1], item[0])):
        if count <= warn_limit:
            continue
        if target in whitelist:
            resolved = _resolve(whitelist[target])
            if isinstance(resolved, Decision):
                continue
            if isinstance(resolved, Debt):
                debt_items.append((target, count))
                continue
        if max_limit is not None and count > max_limit:
            continue
        soft.append((target, count))
    out = []
    if soft:
        noun = singular if len(soft) == 1 else plural
        worst = ", ".join(f"{t} ({n})" for t, n in soft[:3])
        out.append(f"{len(soft)} {noun} over {warn_limit} {unit}, worst: {worst}")
    if debt_items:
        noun = singular if len(debt_items) == 1 else plural
        worst = ", ".join(f"{t} ({n})" for t, n in debt_items[:3])
        out.append(
            f"{len(debt_items)} Debt-whitelisted {noun} over {warn_limit} {unit}, worst: {worst}"
        )
    return out


class FileLineLimit(Rule):
    """Source files matching `globs` stay within `warn_lines` warned and `max_lines` maximum unless whitelisted: a
    `Decision` says the size is right, and `Oversize(debt, lines)` carries a wrong size that may only shrink.
    """

    class_reason = "A long file loads unrelated code into every change that touches it, so its size is capped and an exception names its own reason, and a size carried as debt never grows."
    class_kind = GovernanceKind.WORKFLOW
    relations = {"because": RESTS_ON, "whitelist": RESTS_ON}
    globs: tuple
    warn_lines: int = 500
    max_lines: "int | None" = 800
    exclude: tuple = ()
    whitelist: dict = dataclasses.field(default_factory=dict)

    def _scan(self) -> list[tuple[str, int]]:
        cache = _run_cache
        if cache is not None and self in cache:
            return cache[self]
        generated = {
            Path(o.path).as_posix() for o in objects() if isinstance(o, Generated)
        }
        hits = []
        for path in _project_files():
            if path in generated or any(_glob_match(path, pat) for pat in self.exclude):
                continue
            if not any(_glob_match(path, pat) for pat in self.globs):
                continue
            lines = len(
                (ROOT / path).read_text(encoding="utf-8", errors="replace").splitlines()
            )
            hits.append((path, lines))
        if cache is not None:
            cache[self] = hits
        return hits

    def check(self):
        return _check_ratchet(
            dict(self._scan()), self.warn_lines, self.max_lines, self.whitelist
        )

    def warn(self):
        return _warn_limit(
            self._scan(),
            self.warn_lines,
            self.max_lines,
            {
                t: e.debt if isinstance(e, Oversize) else e
                for t, e in self.whitelist.items()
            },
            "file",
            "files",
            "lines",
        )


class DirectoryFileLimit(Rule):
    """Tracked directories stay within `warn_files` direct entries warned and `max_files` maximum unless whitelisted
    with a `Decision` or `Debt`."""

    class_reason = "A flat directory hides module boundaries and forces broad scans, so its entries are capped and an exception names its own reason."
    class_kind = GovernanceKind.LAYOUT
    relations = {"because": RESTS_ON, "whitelist": RESTS_ON}
    warn_files: int = 12
    max_files: "int | None" = 20
    exclude: tuple = ()
    whitelist: dict = dataclasses.field(default_factory=dict)

    def _scan(self) -> list[tuple[str, int]]:
        cache = _run_cache
        if cache is not None and self in cache:
            return cache[self]
        generated = {
            Path(o.path).as_posix() for o in objects() if isinstance(o, Generated)
        }
        entries: dict[str, set[str]] = {}
        for path in _project_files():
            if path in generated or any(_glob_match(path, pat) for pat in self.exclude):
                continue
            parts = PurePosixPath(path).parts
            for i in range(len(parts)):
                parent = "." if i == 0 else "/".join(parts[:i])
                if parent != "." and any(
                    _glob_match(parent, pat) for pat in self.exclude
                ):
                    break
                entries.setdefault(parent, set()).add(parts[i])
        hits = [
            (d, len(children))
            for d, children in entries.items()
            if len(children) > self.warn_files
            or (self.max_files is not None and len(children) > self.max_files)
        ]
        if cache is not None:
            cache[self] = hits
        return hits

    def check(self):
        return _check_limit(
            self._scan(),
            self.max_files,
            self.whitelist,
            lambda d, n, m: (
                f"{d} has {n} entries, over {m}: split into subdirectories or whitelist with a Decision or Debt"
            ),
        )

    def warn(self):
        return _warn_limit(
            self._scan(),
            self.warn_files,
            self.max_files,
            self.whitelist,
            "directory",
            "directories",
            "entries",
        )


class EveryPathHasPart(Rule):
    """Every tracked top-level path belongs to a declared module unless excluded or whitelisted with a `Decision` or `Debt`."""

    class_reason = "Every tracked top-level path belongs to a declared module or whitelisted exception so files cannot drift outside the map."
    class_kind = GovernanceKind.LAYOUT
    relations = {"because": RESTS_ON, "whitelist": RESTS_ON}
    exclude: tuple = ()
    whitelist: dict = dataclasses.field(default_factory=dict)

    def _unowned(self) -> list[str]:
        modules = [o for o in objects() if isinstance(o, Module)]
        loose = set()
        for path in _project_files():
            if any(_glob_match(path, pat) for pat in self.exclude):
                continue
            if not any(m.owns(path) > 0 for m in modules):
                loose.add(PurePosixPath(path).parts[0])
        return sorted(loose)

    def check(self):
        candidates = self._unowned()
        found, exempt = _validate_whitelist(set(candidates), self.whitelist)
        for top in candidates:
            if top not in exempt:
                found.append(f"no module owns {top}")
        return found

    def warn(self):
        debt_items = [
            top
            for top in self._unowned()
            if any(
                _whitelist_hit(top, target) and isinstance(_resolve(reason), Debt)
                for target, reason in self.whitelist.items()
            )
        ]
        if not debt_items:
            return []
        noun = "path" if len(debt_items) == 1 else "paths"
        return [
            f"{len(debt_items)} Debt-whitelisted unowned {noun}, first: {', '.join(debt_items[:3])}"
        ]


_GOVERNANCE = (Standard, Placement, Rule, Generated, Document)


def _governance_kind(obj: KnowledgeObject) -> "GovernanceKind | None":
    if isinstance(obj, Placement):
        return GovernanceKind.LAYOUT
    if isinstance(obj, Standard):
        return obj.kind
    if isinstance(obj, Rule):
        return obj.kind or type(obj).class_kind
    return None


# --- What each relation joins -------------------------------------------------------------------------------------
# Strict by design: a pairing no project has needed fails, and the skill adds it, with a fixture, when one does.

_GROUNDS = (
    Premise,
    Decision,
    Concept,
    Constraint,
    Strategy,
    Evidence,
    Module,
    Actor,
    Debt,
)  # what can be rested on
JOINS: dict = {
    COMPOSITION: (
        (Module, Module),
        (Feature, Feature),
        (Story, Feature),
        (Criterion, Story),
        (Section, (Guide, Page, Section)),
    ),
    USE: ((Module, Module),),
    SATISFY: ((Module, (Feature, Story, Quality)),),
    VERIFY: ((Fact, Evidence),),
    APPLIES_TO: (
        (
            (Story, Circumstance, Actor, Guide, Generated, Document),
            (Situation, User, Agent),
        ),
        (Agent, User),
    ),
    RESTS_ON: (
        (
            Need,
            Premise,
        ),  # requirements rest only on requirements and facts, never on the architecture above them
        (Fact, Fact),
        (
            (
                Constraint,
                Strategy,
                Concept,
                Decision,
                Module,
                Actor,
                Scenario,
                Node,
                Debt,
                Rule,
                Standard,
                Placement,
                Guide,
                Page,
                Section,
                Document,
            ),
            _GROUNDS,
        ),
    ),
    TRACE: ((KnowledgeObject, KnowledgeObject),),
}


def _names(classes) -> str:
    return ", ".join(c.__name__ for c in _many(classes))


def _joins(graph: "Graph") -> list[tuple[str, _Problem]]:
    found = []
    for obj in graph.objs:
        for field, relation, target in graph.edges[obj]:
            if relation is None:
                continue
            pairs = JOINS[relation]
            if any(isinstance(obj, s) and isinstance(target, t) for s, t in pairs):
                continue
            allowed = [_names(t) for s, t in pairs if isinstance(obj, s)]
            found.append(
                (
                    graph.name_of[obj],
                    f"{field}: holds {graph.name_of[target]}, a {type(target).__name__}, which `{relation.value}` from a {type(obj).__name__} "
                    + (
                        f"cannot reach; it reaches only {'; '.join(allowed)}"
                        if allowed
                        else "cannot reach, since it starts from no such class"
                    ),
                )
            )
    return found


def _exists(path: str) -> list[_Problem]:
    return [] if (ROOT / path).exists() else [f"path does not exist: {path}"]


@dataclasses.dataclass(frozen=True)
class Project:
    name: str
    budget: (
        int  # first layer's limit, in estimated tokens (UTF-8 bytes / 4, rounded up)
    )
    check_timeout: float = (
        3  # seconds the briefing gives each check(); `check` gives them no limit
    )
    where_budget: int | None = (
        8000  # estimated tokens one `where` may print before it warns; None: never
    )
    reason_limit: int | None = (
        20  # objects that may name one object as their reason before it warns; None: never
    )
    command: str = (
        f"python -m {_PACKAGE}"  # command printed in the briefing and render diagnostics
    )


# --- The graph ---------------------------------------------------------------------------------------------------

_current: "Graph | None" = None
_project: "Project | None" = None


def _runner() -> str:
    return _project.command if _project else f"python -m {_PACKAGE}"


def objects() -> list[KnowledgeObject]:
    """Every object of the package being run, for a Rule's check."""
    return list(_current.objs) if _current else []


def _links(value, relation):
    """Every (relation, object) a field's value holds. Inside an element, each of its fields carries its own relation."""
    if isinstance(value, KnowledgeObject):
        yield relation, value
    elif callable(value) and not isinstance(value, type):
        yield from _links(value(), relation)
    elif dataclasses.is_dataclass(value) and not isinstance(value, type):
        own = _relations(type(value))
        for f in dataclasses.fields(value):
            yield from _links(getattr(value, f.name), own.get(f.name))
    elif isinstance(value, (list, tuple, set, frozenset)):
        for item in value:
            yield from _links(item, relation)
    elif isinstance(value, dict):
        for item in value.values():
            yield from _links(item, relation)


def _classes(base=KnowledgeObject):
    for sub in base.__subclasses__():
        yield sub
        yield from _classes(sub)


def _root(module: Module) -> Module:
    while module.parent is not None:
        module = module.parent
    return module


def _above(module: Module) -> list[Module]:
    """The modules that contain this one, nearest first."""
    out = []
    while module.parent is not None:
        module = module.parent
        out.append(module)
    return out


class Graph:
    def __init__(self, package: str):
        bound: dict = {}
        for modname, mod in list(sys.modules.items()):
            if (
                mod is None
                or not modname.startswith(package + ".")
                or modname == __name__
            ):
                continue
            for key, val in list(vars(mod).items()):
                if (
                    isinstance(val, KnowledgeObject)
                    and getattr(val, "_home", None) == modname
                ):
                    bound.setdefault(val, []).append(
                        f"{modname[len(package) + 1 :]}.{key}"
                    )
        self.naming: list[tuple[str, _Problem]] = []
        self.name_of: dict = {}
        for obj in (o for o in gc.get_objects() if isinstance(o, KnowledgeObject)):
            names = sorted(bound.get(obj, []))
            if len(names) == 1:
                self.name_of[obj] = names[0]
                continue
            self.name_of[obj] = (
                f"<unnamed {type(obj).__name__}: {obj.summary[:30]}>"
                if not names
                else names[0]
            )
            self.naming.append(
                (
                    self.name_of[obj],
                    (
                        "bound to no name in the package"
                        if not names
                        else f"bound to several names: {', '.join(names)}"
                    ),
                )
            )
        self.naming.sort()
        self.objs = sorted(
            self.name_of, key=lambda o: (o not in bound, self.name_of[o])
        )
        self.edges: dict = {}  # object -> [(field, relation, target)]
        for o in self.objs:
            declared, links = _relations(type(o)), []
            for k, v in vars(o).items():
                if k.startswith("_"):
                    continue
                try:
                    found = [
                        (k, r, t)
                        for r, t in _links(v, declared.get(k))
                        if t in self.name_of
                    ]
                except Exception as exc:
                    self.naming.append(
                        (
                            self.name_of[o],
                            f"{k}: a reference does not resolve: {type(exc).__name__}: {exc}",
                        )
                    )
                    continue
                if any(r is None for _, r, _ in found):
                    self.naming.append(
                        (
                            self.name_of[o],
                            f"{k}: holds objects, but {type(o).__name__} declares no relation for it in `relations`",
                        )
                    )
                links += found
            self.edges[o] = links
        self.out = {
            o: list(dict.fromkeys(t for _, _, t in self.edges[o])) for o in self.objs
        }
        self.inn = {o: [] for o in self.objs}
        self.near = {
            o: set() for o in self.objs
        }  # linked by any relation but a trace, either way
        for o in self.objs:
            for r in self.out[o]:
                self.inn[r].append(o)
            for _, relation, r in self.edges[o]:
                if relation is not TRACE:
                    self.near[o].add(r)
                    self.near[r].add(o)
        self.home = self._homes(package)

    def _homes(self, package: str) -> dict:
        """The module owning the file each object is defined in. The module owning the package itself is no object's
        home: knowledge about the system is not part of the module that holds the knowledge.
        """
        modules = [o for o in self.objs if isinstance(o, Module)]

        def owner(file):
            try:
                path = Path(file).resolve().relative_to(ROOT).as_posix()
                score, module = max(
                    ((m.owns(path), m) for m in modules),
                    key=lambda c: c[0],
                    default=(0, None),
                )
            except Exception:
                return None
            return module if score else None

        root = owner(getattr(sys.modules.get(package), "__file__", None) or "")
        homes = {}
        for o in self.objs:
            if not isinstance(o, Module):
                module = owner(
                    getattr(sys.modules.get(o._home), "__file__", None) or ""
                )
                if module is not None and module is not root:
                    homes[o] = module
        return homes

    def touching(self, obj) -> list:
        """The modules an object belongs with: those linked to it by any relation but a trace, and the one owning its file."""
        near = sorted(
            (m for m in self.near[obj] if isinstance(m, Module)),
            key=self.name_of.__getitem__,
        )
        return near + ([self.home[obj]] if obj in self.home else [])

    def areas(self, obj) -> list[Module]:
        if isinstance(obj, Module):
            return [_root(obj)]
        return sorted(
            {_root(m) for m in self.touching(obj)}, key=self.name_of.__getitem__
        )

    def within(self, area: Module) -> set:
        """The module and every part below it, at any depth."""
        return {
            o
            for o in self.objs
            if isinstance(o, Module) and (o is area or area in _above(o))
        }

    def members(self, area: Module) -> list:
        """What belongs to the module: its parts, and the objects that reference or are referenced by any of them."""
        inside = self.within(area)

        def belongs(o) -> bool:
            if isinstance(o, Module):
                return o in inside
            return any(m in inside for m in self.touching(o))

        return [o for o in self.objs if belongs(o)]

    def find(self, name: str):
        hits = [o for o in self.objs if self.name_of[o] == name] or [
            o for o in self.objs if self.name_of[o].endswith("." + name)
        ]
        if len(hits) != 1:
            raise SystemExit(
                f"{'no object' if not hits else 'ambiguous name'}: {name}"
                + (f" ({', '.join(self.name_of[o] for o in hits)})" if hits else "")
            )
        return hits[0]


def _run_method(obj, method: str, limit) -> tuple[list[_Problem], bool]:
    def call():
        try:
            return list(getattr(obj, method)()), False
        except Exception as exc:
            return [f"{method} raised {type(exc).__name__}: {exc}"], True

    if limit is None:
        return call()
    result: list = []
    worker = threading.Thread(target=lambda: result.append(call()), daemon=True)
    worker.start()
    worker.join(limit)
    return result[0] if result else ([f"{method} exceeded {limit:g} s"], True)


def _run_check(obj, limit):
    return _run_method(obj, "check", limit)[0]


def _cycles(graph: Graph) -> list[tuple[str, _Problem]]:
    state: dict = {}
    stack: list = []
    found: dict = {}

    def visit(obj):
        state[obj] = 1
        stack.append(obj)
        for ref in graph.out[obj]:
            if ref.acyclic and state.get(ref) == 1:
                loop = stack[stack.index(ref) :]
                found[frozenset(loop)] = loop + [ref]
            elif ref.acyclic and ref not in state:
                visit(ref)
        stack.pop()
        state[obj] = 2

    for obj in graph.objs:
        if obj.acyclic and obj not in state:
            visit(obj)
    return [
        (
            graph.name_of[loop[0]],
            "cycle: " + " -> ".join(graph.name_of[o] for o in loop),
        )
        for loop in found.values()
    ]


def _structure(graph: Graph) -> list[tuple[str, _Problem]]:
    """What a module may depend on: a module that is not its whole or its part, and a dependency between parts
    is also declared by the parts that contain them, one level below their nearest common whole.
    """
    found = []
    for mod in (o for o in graph.objs if isinstance(o, Module)):
        name, up = graph.name_of[mod], _above(mod)
        for dep in mod.depends_on:
            if not isinstance(dep, Module):
                continue  # what `use` may join is checked by JOINS
            theirs = [dep] + _above(dep)
            if dep is mod or dep in up or mod in theirs:
                found.append(
                    (
                        name,
                        f"depends on {graph.name_of[dep]}, which contains it or is contained by it",
                    )
                )
                continue
            common = next((x for x in up if x in theirs), None)
            if common is None:
                continue  # different wholes: nothing above them to agree with
            mine = ([mod] + up)[: ([mod] + up).index(common)]
            wide = theirs[: theirs.index(common)]
            lifted, target = mine[-1], wide[-1]
            if (
                lifted is not mod or target is not dep
            ) and target not in lifted.depends_on:
                found.append(
                    (
                        name,
                        f"depends on {graph.name_of[dep]}, so {graph.name_of[lifted]} must depend on "
                        f"{graph.name_of[target]}: a dependency between parts shows one level up",
                    )
                )
    return found


def _requirements(graph: Graph) -> list[tuple[str, _Problem]]:
    """The requirement layer's tree is whole; that its references point down only is checked by JOINS."""
    found = []
    for obj in graph.objs:
        name = graph.name_of[obj]
        if isinstance(obj, Story) and not any(
            isinstance(o, Criterion) and o.of is obj for o in graph.inn[obj]
        ):
            found.append((name, "has no criterion: say how one observes it is met"))
        if isinstance(obj, Criterion) and obj.of is None and not obj.provisional:
            found.append(
                (
                    name,
                    "belongs to no story; only a provisional criterion may wait for one",
                )
            )
        if isinstance(obj, Feature) and obj.parent is None and not obj.serves:
            found.append((name, "is a top-level feature serving no goal"))
    return found


def _unattached(graph: Graph) -> list[tuple[str, _Problem]]:
    """An object that no chain of relations other than traces joins to a module, to the file a module owns, or to a
    system-wide object dangles: nothing in the architecture would notice it go stale. Requirements and facts have their
    own rules, and a chain does not pass through them, or every object resting on a goal would be joined.
    """

    def placed(o) -> bool:
        return isinstance(o, Module) or o.anywhere or o in graph.home

    found = []
    for obj in graph.objs:
        if isinstance(obj, Premise) or placed(obj):
            continue
        seen, queue = {obj}, [obj]
        while queue and not any(placed(o) for o in seen):
            for o in graph.near[queue.pop()] - seen:
                if not isinstance(o, Premise):
                    seen.add(o)
                    queue.append(o)
        if not any(placed(o) for o in seen):
            found.append(
                (
                    graph.name_of[obj],
                    "belongs to no module: no relation but a trace joins it, even through other objects, to a module or a system-wide object",
                )
            )
    return found


def _satisfied(graph: Graph) -> list[tuple[str, _Problem]]:
    """Once a project has features, every area is responsible for one, every feature has a module responsible for it,
    its stories or its sub-features, and every scenario names the requirements it serves.
    """
    if not any(isinstance(o, Feature) for o in graph.objs):
        return []
    met = {t for o in graph.objs for _, r, t in graph.edges[o] if r is SATISFY}
    modules = [o for o in graph.objs if isinstance(o, Module)]

    def feature_met(f) -> bool:
        return f in met or any(
            (isinstance(o, Story) and o.of is f and o in met)
            or (isinstance(o, Feature) and o.parent is f and feature_met(o))
            for o in graph.inn[f]
        )

    found = [
        (
            graph.name_of[a],
            "satisfies nothing: name in `satisfies` the features or qualities it, or a part of it, is responsible for",
        )
        for a in modules
        if a.parent is None and not any(m.satisfies for m in graph.within(a))
    ]
    found += [
        (
            graph.name_of[f],
            "no module satisfies it, one of its stories, or a sub-feature",
        )
        for f in graph.objs
        if isinstance(f, Feature) and not feature_met(f)
    ]
    found += [
        (
            graph.name_of[s],
            "serves nothing: name in `serves` the stories, qualities or features this scenario exists for",
        )
        for s in graph.objs
        if isinstance(s, Scenario) and not s.serves
    ]
    return found


def _guide_names(graph: Graph) -> list[tuple[str, _Problem]]:
    """A guide is asked for, and cited, by the last part of its name, so no two may share it."""
    names: dict = {}
    for guide in (o for o in graph.objs if isinstance(o, Guide)):
        names.setdefault(_short(guide), []).append(graph.name_of[guide])
    return [
        (full[0], f"shares the guide name {short} with {', '.join(full[1:])}")
        for short, full in names.items()
        if len(full) > 1
    ]


def _reason_structure(
    graph: Graph, project: Project
) -> tuple[list[tuple[str, _Problem]], list[tuple[str, _Problem]]]:
    """What the reasons of the objects say about each other: (failures, warnings).

    An object that names a need refined into parts has not said which part it rests on, and fails. A reason named by more
    objects than the project allows is warned, because it is probably several dimensions that no dependent has told apart.
    Two reasons of one object, one resting on the other, are not redundant: they may say what it serves and what it builds on.
    """
    cited = {
        obj: {
            t
            for f, r, t in graph.edges[obj]
            if r is RESTS_ON and obj.reasoned and f == obj.reasoned
        }
        for obj in graph.objs
    }
    parts: dict = {}
    for obj in graph.objs:
        for f, _, t in graph.edges[obj]:
            if f == "refines":
                parts.setdefault(t, []).append(obj)

    def within(need) -> set:
        return {p for part in parts.get(need, []) for p in {part} | within(part)}

    def label(obj) -> str:
        return graph.name_of[obj]

    carried: dict = {}
    for obj, targets in cited.items():
        for t in targets:
            carried.setdefault(t, []).append(obj)
    failed: list[tuple[str, _Problem]] = []
    warned: list[tuple[str, _Problem]] = []
    for target, dependents in carried.items():
        for dep in dependents:
            if target in parts:
                named = cited[dep] & within(target)
                failed.append(
                    (
                        label(dep),
                        (
                            f"names {label(target)} and its part {label(sorted(named, key=label)[0])}: drop {label(target)}"
                            if named
                            else f"names {label(target)}, which is refined into {', '.join(label(p) for p in parts[target])}: name the part it rests on"
                        ),
                    )
                )
        if project.reason_limit is not None and len(dependents) > project.reason_limit:
            kinds: dict = {}
            for dep in dependents:
                kinds[type(dep).__name__] = kinds.get(type(dep).__name__, 0) + 1
            mix = ", ".join(
                f"{n} {k}" for k, n in sorted(kinds.items(), key=lambda kv: -kv[1])[:4]
            )
            warned.append(
                (
                    label(target),
                    f"{len(dependents)} objects name it as their reason ({mix}), more than the {project.reason_limit} a reason may carry, so it is probably several dimensions: "
                    + (
                        "refine it into one quality for each, and move each dependent to the one it rests on"
                        if isinstance(target, (Goal, Quality))
                        else "give each dependent the reason it really rests on"
                    ),
                )
            )
    return failed, warned


def _evaluate(
    graph: Graph, project: Project, limit, size: int
) -> tuple[list[tuple[str, _Problem]], list[tuple[str, _Problem]]]:
    global _run_cache, _project
    prev, prev_proj, _run_cache, _project = _run_cache, _project, {}, project
    try:
        found = (
            list(graph.naming)
            + _structure(graph)
            + _requirements(graph)
            + _guide_names(graph)
        )
        found += _joins(graph) + _unattached(graph) + _satisfied(graph)
        reason_failed, warned = _reason_structure(graph, project)
        found += reason_failed
        for obj in graph.objs:
            name = graph.name_of[obj]
            found += [(name, p) for p in _sentence_problems(obj)]
            found += [(name, p) for p in _run_check(obj, limit)]
            w_items, w_err = _run_method(obj, "warn", limit)
            if w_err:
                found += [(name, p) for p in w_items]
            else:
                warned += [(name, w) for w in w_items]
            if not isinstance(obj, Criterion) and getattr(obj, "tests", ()):
                found += [(name, p) for p in _check_tests(obj.tests)]
            if isinstance(obj, Scenario):
                for field, _, target in graph.edges[obj]:
                    if field == "serves" and not isinstance(
                        target, (Goal, Feature, Story, Quality)
                    ):
                        found.append(
                            (
                                name,
                                f"serves {graph.name_of[target]}: a Scenario's `serves` names only a Goal, Feature, Story or Quality",
                            )
                        )
            unknowns = (
                [
                    v
                    for b in _many(getattr(obj, obj.reasoned))
                    if isinstance((v := _resolve(b)), Unknown)
                ]
                if obj.reasoned == "because"
                else []
            )
            for u in unknowns:
                warned.append(
                    (name, f"reason unknown: {u.note}" if u.note else "reason unknown")
                )
            if (
                obj.reasoned
                and not type(obj).class_reason
                and not unknowns
                and not any(
                    isinstance(_resolve(b), KnowledgeObject)
                    for b in _many(getattr(obj, obj.reasoned))
                )
            ):
                found.append(
                    (
                        name,
                        f"gives no reason: `{obj.reasoned}` references no requirement, fact or other object, and its class gives none",
                    )
                )
            if obj.collect and not graph.inn[obj]:
                found.append(
                    (
                        name,
                        "nothing references it, so it leaves (Git keeps it)",
                    )
                )
        found += _cycles(graph)
        doc_rules = [o for o in graph.objs if isinstance(o, EveryFileIsDocument)]
        exact, prefixes = _known_documents()
        loose_docs = [
            p
            for p in _project_files()
            if _glob_match(p, "**/*.md")
            and p not in exact
            and not any(p.startswith(pre) for pre in prefixes)
            and not any(
                any(_glob_match(p, g) for g in _many(r.glob)) for r in doc_rules
            )
        ]
        if loose_docs:
            noun = "file matches" if len(loose_docs) == 1 else "files match"
            found.append(
                (
                    "structure",
                    f"{len(loose_docs)} {noun} **/*.md and no Document or Generated names them, first: {', '.join(loose_docs[:3])}",
                )
            )
        entry = ROOT / "AGENTS.md"
        if entry.is_file() and BRIEFING_RULE not in " ".join(
            entry.read_text("utf-8").split()
        ):
            found.append(
                (
                    "structure",
                    f"AGENTS.md lacks the reading rule for the briefing command: import `BRIEFING_RULE` from the meta-code and render it beside the command ({BRIEFING_RULE})",
                )
            )
        answered = {c for o in graph.objs for c in o.chapter}
        covered = {
            c for o in graph.objs if isinstance(o, Document) for c in o.unmigrated
        }
        found += [
            ("structure", f"arc42 chapter {n} has no object")
            for n in range(1, 13)
            if n not in answered and n not in covered
        ]
        gov_covered = {k for o in graph.objs if (k := _governance_kind(o)) is not None}
        found += [
            ("structure", f"governance kind {k.value} has no object")
            for k in GovernanceKind
            if k not in gov_covered
        ]
        if size > project.budget:
            found.append(
                (
                    "structure",
                    f"first layer is {size} tokens, over the budget of {project.budget}",
                )
            )
        legacy_detail = sorted(
            {
                c.__name__
                for obj in graph.objs
                for c in type(obj).__mro__
                if c is not KnowledgeObject
                and issubclass(c, KnowledgeObject)
                and "detail" in vars(c)
                and callable(vars(c)["detail"])
            }
        )
        for cls_name in legacy_detail:
            found.append(
                (
                    "structure",
                    f"{cls_name} defines `detail()`, which is replaced by `binding()` for `where` and `show <name>` for full fields",
                )
            )
        if project.where_budget is not None:
            parents = {
                _resolve(m.parent)
                for m in graph.objs
                if isinstance(m, Module) and m.parent is not None
            }
            over = []
            for m in graph.objs:
                if isinstance(m, Module) and m not in parents:
                    printed, _, _ = _where_for(graph, m)
                    tokens = _tokens(printed)
                    if tokens > project.where_budget:
                        over.append((tokens, graph.name_of[m]))
            if over:
                over.sort(key=lambda item: (-item[0], item[1]))
                worst_tokens, worst_name = over[0]
                noun = "module" if len(over) == 1 else "modules"
                warned.append(
                    (
                        "structure",
                        f"{len(over)} {noun} over the where budget of {project.where_budget:,}, worst: {worst_name} ({worst_tokens:,})",
                    )
                )
        return found, sorted(warned)
    finally:
        _run_cache, _project = prev, prev_proj


def problems(
    graph: Graph, project: Project, limit, size: int
) -> list[tuple[str, _Problem]]:
    return _evaluate(graph, project, limit, size)[0]


# --- Output ------------------------------------------------------------------------------------------------------


def _tokens(text: str) -> int:
    return -(-len(text.encode()) // 4)


def _line(graph, obj):
    tag = f" [{obj.tag()}]" if obj.tag() else ""
    return f"- {graph.name_of[obj]}{tag}: {obj.summary}"


def first_layer(graph: Graph, project: Project) -> str:
    out = [f"# {project.name}: briefing"]
    full = sorted(
        (o for o in graph.objs if o.full),
        key=lambda o: (not isinstance(o, Goal), type(o).__name__, graph.name_of[o]),
    )
    shown = None
    for obj in full:
        if type(obj) is not shown:
            shown = type(obj)
            out += ["", f"## {shown.__name__}"]
        out += ["", f"### {graph.name_of[obj]}", obj.summary] + [
            p for p in obj.prose() if p.strip()
        ]
    kinds = sum("question" in vars(c) for c in _classes())
    members: dict = {}
    for obj in graph.objs:
        for area in graph.areas(obj) or [None] * (
            not isinstance(obj, (Premise, *_GOVERNANCE))
        ):
            members.setdefault(area, []).append(obj)
    out += ["", "## Areas"]
    out += [
        f"- {graph.name_of[a]} ({len(m)}): {a.summary}"
        for a, m in sorted(
            members.items(), key=lambda kv: graph.name_of.get(kv[0], "~")
        )
        if a
    ]
    if None in members:
        out.append(
            f"- {_NAMELESS} ({len(members[None])}): architectural objects that touch no module"
        )
    cmd = project.command
    out += [
        "",
        "## Ask further",
        f"- a file or a symptom in hand: `{cmd} where <path>` names the module that owns the file and what binds a change to it, each rule and rejected option in full",
        f"- a module name: `{cmd} area <module>`",
        f"- an object name: `{cmd} show <name>` prints every field and relation of one object in full",
        f"- every object of a class: `{cmd} list <Class>`",
        f"- what rests on a premise: `{cmd} chain <name> [depth]` (a tree), or `dependents <name>` (flat, with distance)",
        f"- `help` describes every command; `check` runs every check; `types` lists the {kinds} classes of object, each with its question, its object count and its fields",
    ]
    if any(isinstance(o, (Feature, Story, Criterion)) for o in graph.objs):
        out.insert(
            -1,
            f"- what the product must do: `{cmd} requirements [situation]` prints features, stories and criteria, each with how it is verified",
        )
    if any(isinstance(o, _GOVERNANCE) for o in graph.objs):
        out.insert(
            -1,
            f"- how this repository and its knowledge are governed: `{cmd} governance [kind]` prints standards, placements, rules and managed files",
        )
    out.insert(
        -1,
        f"- what to do at one moment of a task: `{cmd} guide <name>` reads the standards skill's guides (`coding` before you design or change code or recommend a change to an interface, `defects` when behaviour differs from what is expected, `reporting` before you report) and this project's own, which `list Guide` names",
    )
    return "\n".join(out)


def warnings(graph: Graph, limit=None) -> list[tuple[str, _Problem]]:
    """What is known and declared but not done: shown in every briefing, never a failure."""
    out = []
    for obj in graph.objs:
        w_items, w_err = _run_method(obj, "warn", limit)
        if not w_err:
            out += [(graph.name_of[obj], w) for w in w_items]
    return sorted(out)


def _tally(found, label: str) -> str:
    counts: dict = {}
    for subject, _ in found:
        counts[subject] = counts.get(subject, 0) + 1
    shown = [f"{s} ({n})" for s, n in sorted(counts.items())]
    more = f", +{len(shown) - 10} more" if len(shown) > 10 else ""
    return f"{len(found)} {label}: {', '.join(shown[:10])}{more}"


def health(found, warned=()) -> str:
    """Failures are counted; every warning is listed, so what waits for the user is in front of them each session."""
    if not found and not warned:
        return "clean"
    head = (
        f"{_tally(found, 'failing')}. Run `check` for the details."
        if found
        else "no failures"
    )
    return "\n".join(
        [head] + [f"warning: {subject}: {note}" for subject, note in warned]
    )


def _requirement_tree(graph: Graph, situation=None) -> list[str]:
    """Features, their stories and the stories' criteria, each criterion tagged with how it is verified. Given a
    situation, only the stories that happen in it."""
    if situation is not None and not isinstance(situation, Situation):
        raise SystemExit(f"not a situation: {graph.name_of[situation]}")

    def kids(cls, attr, owner):
        return [
            o for o in graph.objs if isinstance(o, cls) and getattr(o, attr) is owner
        ]

    def story(s, indent):
        users = [u for u in _many(s.user) if u is not None]
        agents = [a for a in _many(s.agent) if a is not None]
        if users and agents:
            who = f"{', '.join(graph.name_of[u] for u in users)} or {', '.join(graph.name_of[a] for a in agents)}"
        elif agents:
            acts = list(
                dict.fromkeys(
                    u for a in agents for u in _many(a.acts_for) if u is not None
                )
            )
            who = f"{', '.join(graph.name_of[a] for a in agents)} for {', '.join(graph.name_of[u] for u in acts)}"
        else:
            who = ", ".join(graph.name_of[u] for u in users)
        where = f"; in {graph.name_of[s.situation]}" if s.situation else ""
        lines = [f"{indent}- {graph.name_of[s]}: {s.summary} (as {who}{where})"]
        return lines + [
            f"{indent}  {_line(graph, c)}" for c in kids(Criterion, "of", s)
        ]

    def feature(f, indent):
        stories = [
            x
            for x in kids(Story, "of", f)
            if situation is None or x.situation is situation
        ]
        below = [
            line
            for sub in kids(Feature, "parent", f)
            for line in feature(sub, indent + "  ")
        ]
        if situation is not None and not stories and not below:
            return []
        lines = [f"{indent}{_line(graph, f)}"]
        return (
            lines + [line for x in stories for line in story(x, indent + "  ")] + below
        )

    out = [f"## Requirements{' in ' + graph.name_of[situation] if situation else ''}"]
    out += [
        line
        for f in graph.objs
        if isinstance(f, Feature) and f.parent is None
        for line in feature(f, "")
    ]
    loose = [c for c in graph.objs if isinstance(c, Criterion) and c.of is None]
    if loose and situation is None:
        out += ["", "## Criteria in no story"] + [_line(graph, c) for c in loose]
    return out


def _governance_view(
    graph: Graph, project: Project, kind: "GovernanceKind | None" = None
) -> list[str]:
    title = f"# {project.name}: governance" + (f" ({kind.value})" if kind else "")
    out = [title]
    standards = [
        o
        for o in graph.objs
        if isinstance(o, Standard) and (kind is None or o.kind is kind)
    ]
    placements = [
        o
        for o in graph.objs
        if isinstance(o, Placement) and (kind is None or kind is GovernanceKind.LAYOUT)
    ]
    rules = [
        o
        for o in graph.objs
        if isinstance(o, Rule)
        and (kind is None or (o.kind or type(o).class_kind) is kind)
    ]
    managed = [
        o for o in graph.objs if isinstance(o, (Generated, Document)) and kind is None
    ]
    if standards:
        out += ["", "## Standard"]
        for o in standards:
            out.append(_line(graph, o))
            out.append(f"  {o.rule}")
    if placements:
        out += ["", "## Placement"]
        for o in placements:
            out.append(_line(graph, o))
            if o.rule:
                out.append(f"  {o.rule}")
    if rules:
        out += ["", "## Rule"]
        for o in rules:
            out.append(_line(graph, o))
    if managed:
        out += ["", "## Managed files"]
        for o in managed:
            out.append(f"- {graph.name_of[o]} [{o.path}]: {o.summary}")
    if len(out) == 1:
        out.append("(none)")
    return out


def _chain(graph: Graph, start, depth: int) -> list[str]:
    """What rests on `start`, as a tree: each object once, under the first object that reaches it, with the field that holds the reference."""
    out = [_line(graph, start).removeprefix("- ")]
    seen = {start}

    def walk(obj, level):
        if level == depth:
            return
        for dep in sorted(graph.inn[obj], key=graph.name_of.__getitem__):
            if dep in seen:
                continue
            seen.add(dep)
            fields = ",".join(
                dict.fromkeys(k for k, _, t in graph.edges[dep] if t is obj)
            )
            summary = (
                dep.summary if len(dep.summary) <= 90 else dep.summary[:87] + "..."
            )
            out.append(
                f"{'  ' * (level + 1)}{fields} <- {graph.name_of[dep]}: {summary}"
            )
            walk(dep, level + 1)

    walk(start, 0)
    return out


def _area(graph: Graph, area: Module):
    """What belongs to a module, and the heading that says what it depends on, what uses it and its parts."""
    uses = [
        m for m in graph.inn[area] if isinstance(m, Module) and area in m.depends_on
    ]
    parts = [m for m in graph.objs if isinstance(m, Module) and m.parent is area]

    def names(mods):
        return ", ".join(graph.name_of[m] for m in mods)

    heading = "\n".join(
        [f"## Area {graph.name_of[area]}: {area.summary}"]
        + area.binding()
        + [f"Depends on: {names(area.depends_on)}"] * bool(area.depends_on)
        + [f"Used by: {names(uses)}"] * bool(uses)
        + (
            ["", f"### Parts ({len(parts)})"] + [_line(graph, m) for m in parts]
            if parts
            else []
        )
    )
    return graph.members(area), heading


def _group(graph, objs, heading, binding=False, weigh=None):
    """One heading and each class's objects; `weigh`, when given, receives the bytes each class and object printed."""
    by_class: dict = {}
    for obj in objs:
        by_class.setdefault(type(obj).__name__, []).append(obj)
    out = [heading]
    # Who the module serves comes first, so a reader who stops early has still seen it.
    for name, group in sorted(
        by_class.items(), key=lambda kv: (not isinstance(kv[1][0], Actor), kv[0])
    ):
        out += ["", f"### {name} ({len(group)})"]
        for obj in group:
            first = len(out)
            out.append(_line(graph, obj))
            if binding and not isinstance(obj, Module):
                out += ["  " + line for d in obj.binding() for line in d.splitlines()]
            if weigh is not None:
                size = sum(len(line.encode()) + 1 for line in out[first:])
                weigh[graph.name_of[obj]] = (name, size)
    return out


def _where_for(graph: Graph, part: Module) -> tuple[str, dict, str]:
    members, heading = _area(graph, part)
    up = _above(part)
    members = list(members) + [  # what the wholes it is part of follow binds it too
        o
        for m in up
        for o in graph.out[m] + graph.inn[m]
        if not isinstance(o, Module) and type(o).cascades and o not in members
    ]
    within = " < ".join(graph.name_of[m] for m in up)
    weighed: dict = {}
    printed = "\n".join(
        _group(
            graph, list(dict.fromkeys(members)), heading, binding=True, weigh=weighed
        )
    )
    return printed, weighed, within


def _show_item(graph: Graph, raw) -> str:
    v = _resolve(raw)
    if isinstance(v, KnowledgeObject):
        return f"{graph.name_of[v]}: {v.summary}" if v in graph.name_of else v.summary
    if isinstance(v, Rejected):
        return f"{v.option} ({v.why})"
    if isinstance(v, Oversize):
        return f"{v.lines} lines, {_show_item(graph, v.debt)}"
    if isinstance(v, Unknown):
        return f"unknown: {v.note}" if v.note else "unknown"
    if isinstance(v, Measure):
        unit = f" {v.unit}" if v.unit else ""
        method = f" ({v.method})" if v.method else ""
        return f"{v.what}: {v.value}{unit}{method}"
    if isinstance(v, Point):
        if v.why is not None:
            w = _resolve(v.why)
            why = (
                graph.name_of[w]
                if isinstance(w, KnowledgeObject) and w in graph.name_of
                else str(w)
            )
            return f"{v.claim} — {why}"
        return v.claim
    if isinstance(v, Step):
        if v.how is not None:
            h = _resolve(v.how)
            how = (
                graph.name_of[h]
                if isinstance(h, KnowledgeObject) and h in graph.name_of
                else str(h)
            )
            return f"{v.do} — {how}"
        return v.do
    if isinstance(v, Case):
        return f"when {v.when}: {v.do}"
    if isinstance(v, Question):
        return v.ask
    if isinstance(v, Principle):
        return v.claim
    if isinstance(v, Command):
        return f"`{v.line}`"
    if isinstance(v, Code):
        lines = [v.lines] if isinstance(v.lines, str) else list(v.lines)
        return f"[{v.language}] {len(lines)} lines"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (QualityKind, GovernanceKind)):
        return v.name
    return str(v)


def _show(graph: Graph, obj: KnowledgeObject) -> list[str]:
    cls = type(obj)
    chapter = f", arc42 {', '.join(map(str, cls.chapter))}" if cls.chapter else ""
    out = [f"## {graph.name_of[obj]} ({cls.__name__}{chapter})", obj.summary]
    if obj.tag():
        out.append(f"tag: {obj.tag()}")
    for f in dataclasses.fields(obj):
        if f.name == "summary":
            continue
        val = getattr(obj, f.name)
        if isinstance(val, (tuple, list)):
            if not val:
                continue
            out.append(f"{f.name}:")
            for item in val:
                out.append(f"  - {_show_item(graph, item)}")
        elif isinstance(val, dict):
            if not val:
                continue
            out.append(f"{f.name}:")
            for k in sorted(val):
                out.append(f"  - {k}: {_show_item(graph, val[k])}")
        else:
            v = _resolve(val)
            if v is None or v == "" or v is False:
                continue
            out.append(f"{f.name}: {_show_item(graph, v)}")
    deps = sorted(graph.inn[obj], key=graph.name_of.__getitem__)
    if deps:
        more = f", +{len(deps) - 10} more" if len(deps) > 10 else ""
        out.append(
            f"referenced by ({len(deps)}): {', '.join(graph.name_of[d] for d in deps[:10])}{more}"
        )
    return out


def _over_budget(printed: str, weighed: dict, budget: int | None) -> list[str]:
    """The warning that ends a `where` over its budget: what it weighs, where the weight is, and what to do."""
    tokens = _tokens(printed)
    if budget is None or tokens <= budget:
        return []
    by_class: dict = {}
    counts: dict = {}
    for name, (cls, size) in weighed.items():
        by_class[cls] = by_class.get(cls, 0) + size
        counts[cls] = counts.get(cls, 0) + 1

    def kb(n: int) -> str:
        return f"{n / 1000:.1f} KB"

    classes = sorted(by_class, key=lambda c: -by_class[c])[:3]
    objects = sorted(weighed, key=lambda n: -weighed[n][1])[:3]
    return [
        "",
        f"warning: this output is {kb(len(printed.encode()))} (about {tokens:,} tokens), over the project's where budget of {budget:,}.",
        "  largest classes: "
        + ", ".join(f"{c} {kb(by_class[c])} ({counts[c]})" for c in classes),
        "  longest objects: " + ", ".join(f"{n} {kb(weighed[n][1])}" for n in objects),
        "  A reader who cannot take all of this in should not edit here blind: shorten the longest objects your change touches, tell the user which remain, and do not raise the budget to silence this.",
    ]


def _parameters(cls) -> str:
    return ", ".join(
        f.name
        + (
            ""
            if f.default is dataclasses.MISSING
            and f.default_factory is dataclasses.MISSING
            else "?"
        )
        for f in dataclasses.fields(cls)
    )


def _relation_line(cls) -> list[str]:
    declared = _relations(cls)
    return (
        [f"  relations: {', '.join(f'{k} ({r.value})' for k, r in declared.items())}"]
        if declared
        else []
    )


def describe_types() -> str:
    out = []
    for cls in sorted(_classes(), key=lambda c: c.__name__):
        flags = (
            ["full"] * cls.full
            + ["collect"] * cls.collect
            + ["acyclic"] * cls.acyclic
            + [f"reasoned by {cls.reasoned}"] * bool(cls.reasoned)
            + ["anywhere"] * cls.anywhere
            + ["does not cascade"] * (not cls.cascades)
            + ["abstract"] * bool(cls.__abstractmethods__)
        )
        fields = _parameters(cls)
        chapter = f" [arc42 {', '.join(map(str, cls.chapter))}]" if cls.chapter else ""
        out += [
            f"{cls.__name__}{chapter}{' (' + ', '.join(flags) + ')' if flags else ''}",
            f"  {cls.question}",
            f"  parameters: {fields}  (? = optional)",
        ] + _relation_line(cls)
    for (
        cls
    ) in (
        _ELEMENTS
    ):  # values inside a field, not objects, so `_classes` does not reach them
        out += [
            f"{cls.__name__} (element)",
            f"  {' '.join((cls.__doc__ or '').split())}",
            f"  parameters: {_parameters(cls)}  (? = optional)",
        ] + _relation_line(cls)
    for relation, pairs in JOINS.items():
        out += [f"{relation.value} (relation)"] + [
            f"  {_names(s)} -> {_names(t)}" for s, t in pairs
        ]
    return "\n".join(out)


# --- The runner --------------------------------------------------------------------------------------------------


def _import_error(exc: BaseException) -> str:
    where = ""
    if isinstance(exc, SyntaxError) and exc.filename:
        where = f"{_relative(exc.filename)}:{exc.lineno}: "
    else:
        for frame in reversed(traceback.extract_tb(exc.__traceback__)):
            if (
                Path(frame.filename).name != "_meta.py"
                and _relative(frame.filename) != frame.filename
            ):
                where = f"{_relative(frame.filename)}:{frame.lineno}: "
                break
    return f"IMPORT ERROR, fix this first\n{where}{type(exc).__name__}: {exc}"


def _relative(filename: str) -> str:
    try:
        return Path(filename).resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return filename


def load(package: str):
    pkg = importlib.import_module(package)
    for info in pkgutil.walk_packages(pkg.__path__, package + "."):
        if info.name.rsplit(".", 1)[-1] not in ("_meta", "__main__"):
            importlib.import_module(info.name)
    project = getattr(pkg, "project", None)
    if not isinstance(project, Project):
        raise RuntimeError(f"{package}/__init__.py defines no `project = Project(...)`")
    return Graph(package), project


_COMMANDS: dict = {}


def _command(usage: str, does: str, arity: tuple = (0, 0)):
    """Registers a command: its usage, what it does in one sentence, and how many arguments it takes, beside its code."""

    def register(fn):
        _COMMANDS[usage.split()[0] if usage else ""] = (usage, does, arity, fn)
        return fn

    return register


def _help() -> str:
    return "\n".join(
        f"{usage or '(none)'}: {does}" for usage, does, _, _ in _COMMANDS.values()
    )


@_command(
    "",
    "Prints the first layer: goals and standards in full, the areas, how to ask further, the size against the budget, and the health line.",
)
def _briefing(graph, project, args):
    layer = first_layer(graph, project)
    size = _tokens(layer)
    found, warned = _evaluate(graph, project, project.check_timeout, size)
    print(
        f"{layer}\n\n## Size\nfirst layer: {size} of {project.budget} tokens\n\n## Health\n{health(found, warned)}"
    )


@_command(
    "check",
    "Lists every failure and then every warning, and exits non-zero when anything fails.",
)
def _check(graph, project, args):
    found, warned = _evaluate(
        graph, project, None, _tokens(first_layer(graph, project))
    )
    lines = [f"{subject}: {problem}" for subject, problem in found]
    lines += [f"warning: {subject}: {note}" for subject, note in warned]
    print("\n".join(lines) if lines else "clean")
    raise SystemExit(1 if found else 0)


@_command(
    "types",
    "Lists every class in effect with its question, arc42 chapter, flags and parameters.",
)
def _types(graph, project, args):
    print(describe_types())


@_command(
    "render",
    "Writes every rendered file whose content differs from its objects, and names them.",
)
def _render(graph, project, args):
    written = []
    for obj in (o for o in graph.objs if isinstance(o, Generated)):
        text, file = obj.render(), ROOT / obj.path
        if not file.exists() or file.read_text(encoding="utf-8") != text:
            file.parent.mkdir(parents=True, exist_ok=True)
            file.write_text(text, encoding="utf-8")
            written.append(obj.path)
    print(
        "\n".join(f"wrote {p}" for p in written)
        if written
        else "every rendered file is current"
    )


@_command(
    "guide <name>",
    "Prints a guide as Markdown, named by the last part of its object's name.",
    (1, 1),
)
def _guide(graph, project, args):
    guides = sorted((o for o in graph.objs if isinstance(o, Guide)), key=_short)
    hits = [g for g in guides if _short(g) == args[0]]
    if len(hits) == 1:
        print(hits[0].markdown(), end="")
        return
    own = ", ".join(map(_short, guides)) or "none"
    standards = _standards_dir()
    if standards is None:
        raise SystemExit(
            f"no guide {args[0]}; guides: {own}; the standards skill's guides were not found: install it under "
            f"~/.agents/skills or ~/.claude/skills, or set CCLOVER_STANDARDS to its directory"
        )
    found = subprocess.run(
        [sys.executable, "-m", "knowledge", "guide", args[0]],
        cwd=standards,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    if found.returncode == 0:
        print(found.stdout, end="")
        return
    theirs = found.stderr.strip().rpartition("guides: ")[2] or "none"
    raise SystemExit(
        f"no guide {args[0]}; guides: {own}; standards skill guides: {theirs}"
    )


@_command(
    "requirements [situation]",
    "Prints the features, their stories and the stories' criteria, each tagged with how it is verified; given a situation, only the stories in it.",
    (0, 1),
)
def _requirements_command(graph, project, args):
    print("\n".join(_requirement_tree(graph, graph.find(args[0]) if args else None)))


@_command(
    "governance [kind]",
    "Prints repository governance: standards, placements, automated rules and managed files; given a kind (`layout`, `workflow`, `knowledge`), only that pillar.",
    (0, 1),
)
def _governance_command(graph, project, args):
    kind = None
    if args:
        by_val = {k.value: k for k in GovernanceKind}
        if args[0] not in by_val:
            raise SystemExit(
                f"unknown governance kind {args[0]}; kinds: {', '.join(by_val)}"
            )
        kind = by_val[args[0]]
    print("\n".join(_governance_view(graph, project, kind)))


@_command(
    "area <module|system>",
    "Prints what a module depends on and what uses it, its parts, and every object belonging to it; `system` prints architectural objects that touch no module.",
    (1, 1),
)
def _area_command(graph, project, args):
    if args[0] == "system":
        members = [
            o
            for o in graph.objs
            if not graph.areas(o) and not isinstance(o, (Premise, *_GOVERNANCE))
        ]
        heading = f"## Area {_NAMELESS}"
    else:
        area = graph.find(args[0])
        if not isinstance(area, Module):
            raise SystemExit(f"not a module: {args[0]}")
        members, heading = _area(graph, area)
    print("\n".join(_group(graph, members, heading)))


@_command(
    "where <path>",
    "Names the module that owns a file and prints its area with each object's binding lines, which is what binds a change to the file.",
    (1, 1),
)
def _where(graph, project, args):
    path = _relative(args[0]).removeprefix("./").rstrip("/")
    claims = [(m.owns(path), m) for m in graph.objs if isinstance(m, Module)]
    score, part = max(claims, key=lambda c: c[0], default=(0, None))
    if not score or part is None:
        raise SystemExit(f"no module owns {path}")
    body, weighed, within = _where_for(graph, part)
    printed = (
        f"{path} belongs to {graph.name_of[part]}"
        + (f", part of {within}" if within else "")
        + f"\n{body}"
    )
    print("\n".join([printed] + _over_budget(printed, weighed, project.where_budget)))


@_command(
    "show <name>",
    "Prints every field, relation and dependent count of one object in full.",
    (1, 1),
)
def _show_command(graph, project, args):
    print("\n".join(_show(graph, graph.find(args[0]))))


@_command("list <class>", "Prints every object of a class, one line each.", (1, 1))
def _list(graph, project, args):
    cls = next((c for c in _classes() if c.__name__ == args[0]), None)
    if cls is None:
        raise SystemExit(
            f"no class {args[0]}; classes: {', '.join(sorted(c.__name__ for c in _classes()))}"
        )
    print(
        "\n".join(
            [f"## {cls.__name__}"]
            + [_line(graph, o) for o in graph.objs if isinstance(o, cls)]
        )
    )


@_command(
    "dependents <name>",
    "Prints everything resting on an object, directly or not, each with its distance, for judging a change to a premise.",
    (1, 1),
)
def _dependents(graph, project, args):
    start = graph.find(args[0])
    seen, queue, out = (
        {start},
        deque([(start, 0)]),
        [f"## Dependents of {graph.name_of[start]}"],
    )
    while queue:
        obj, distance = queue.popleft()
        for dep in sorted(graph.inn[obj], key=graph.name_of.__getitem__):
            if dep not in seen:
                seen.add(dep)
                queue.append((dep, distance + 1))
                out.append(f"{distance + 1} {_line(graph, dep)}")
    print("\n".join(out))


@_command(
    "chain <name> [depth]",
    "Prints what rests on an object as a tree, through the fields that link them, three levels deep by default.",
    (1, 2),
)
def _chain_command(graph, project, args):
    print(
        "\n".join(
            _chain(graph, graph.find(args[0]), int(args[1]) if len(args) == 2 else 3)
        )
    )


@_command("help", "Describes every command.")
def _help_command(graph, project, args):
    print(_help())


def main(argv=None):
    global _current, _project
    cast(io.TextIOWrapper, sys.stdout).reconfigure(encoding="utf-8")
    argv = sys.argv[1:] if argv is None else argv
    command, args = (argv[0] if argv else ""), argv[1:]
    usage, _, (least, most), run = _COMMANDS.get(command, ("", "", (-1, -1), None))
    if run is None or not least <= len(args) <= most:
        raise SystemExit(f"unknown command or arguments; the commands are:\n{_help()}")
    try:
        graph, project = load(_PACKAGE)
    except Exception as exc:
        print(_import_error(exc))
        raise SystemExit(1)
    _current, _project = graph, project
    run(graph, project, args)
