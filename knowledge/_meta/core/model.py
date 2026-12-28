"""The object model: relations between objects, the base classes, and what one string may hold."""

import dataclasses
import posixpath
import enum
import inspect
import re
import sys
import types
from abc import ABC, abstractmethod
from typing import ClassVar, Self, cast, dataclass_transform

from .runtime import META, created, current_graph

LIMIT = 240  # characters in one string: every string an object holds is one sentence
_BREAK = re.compile(r"[.!?][\"')\]`*]*\s+[A-Z\"'(`*]")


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
    REFINE = "refine"  # one dimension of a broader requirement: SysML «refine»
    RESTS_ON = "rests on"  # when the target changes, this is judged again: UML dependency in its general sense
    TRACE = "trace"  # a citation or a category, which shows only that something uses the target: SysML «trace»


COMPOSITION, USE, SATISFY, VERIFY, APPLIES_TO, REFINE, RESTS_ON, TRACE = Relation


def relations_of(cls) -> dict:
    """The relation each field of a class declares, a subclass's declaration overriding its base's."""
    out: dict = {}
    for c in reversed(cls.__mro__):
        out.update(vars(c).get("relations", {}))
    return out


class Kind(enum.Enum):
    """An enumeration a field holds, shown by its member's name."""


def _is_meta(frame_globals: dict) -> bool:
    name = frame_globals.get("__name__", "")
    return name == META or name.startswith(META + ".")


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
    grounded: ClassVar[bool] = (
        False  # its reasons must lead, reason by reason, to a confirmed requirement
    )
    anywhere: ClassVar[bool] = (
        False  # may belong to no module: system-wide by nature, or a pointer its own check guards
    )
    cascades: ClassVar[bool] = (
        True  # whether it lists as a rule of its module rather than a counted object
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
        for name in inspect.get_annotations(cls):
            for base in cls.__mro__[1:]:
                if isinstance(
                    vars(base).get(name),
                    (types.FunctionType, classmethod, staticmethod, property),
                ):
                    raise TypeError(
                        f"field `{name}` hides the method {base.__name__}.{name}(); rename the field"
                    )
        dataclasses.dataclass(cls, eq=False, repr=False, kw_only=True)

    def __post_init__(self):
        frame = sys._getframe(1)  # pyright: ignore[reportPrivateUsage]
        while frame and (
            frame.f_code.co_filename == "<string>" or _is_meta(frame.f_globals)
        ):
            frame = frame.f_back
        self._home = (
            frame.f_globals.get("__file__", "") if frame else ""
        )  # the file that created it
        self._order = len(created())
        self._carried = False
        created().append(self)
        # only the class itself names the need it protects: a project's subclass is a rule of its own and gives its reason
        need = vars(type(self)).get("own_need")
        if need is not None and not getattr(self, self.reasoned):
            setattr(self, self.reasoned, (need,))

    def carried_by(self, file: str) -> Self:
        """Marks an object the meta-code carries into every project, made in `file`."""
        self._home, self._carried = file, True
        return self

    def is_carried(self) -> bool:
        return self._carried

    def defined_in(self) -> str:
        """The file that created the object."""
        return self._home

    def creation_order(self) -> int:
        return self._order

    def check(self) -> list[str]:
        return []

    def warn(self) -> list[str]:
        return []

    def tag(self) -> str:
        """A few words shown after the name on a query line, for what a reader chooses by besides the summary."""
        return ""

    def binding(self) -> list[str]:
        """What a reader about to change the code this object governs must know beyond the summary, printed under its
        line in `where`."""
        return []

    def entry(self) -> list[str]:
        why = getattr(self, "why", "")
        return [
            self.summary,
            *self.binding(),
            *([f"why: {why}"] if isinstance(why, str) and why.strip() else []),
        ]

    def governance_kind(self) -> "Kind | None":
        """The pillar of governance this object belongs to, or None when it governs nothing."""
        return None

    def reference(self, names: dict) -> str:
        """The object as `show` prints it inside a field of another."""
        return f"{names[self]}: {self.summary}" if self in names else self.summary

    def cite(self, whole) -> str:
        """The object as a guide or page cites it, `whole` being the one that cites."""
        return f"`{current_graph().name_of[self]}`"

    def run_kind(self) -> type:
        """What renders this object among a section's items: consecutive items of one kind form one block."""
        return type(self)

    def covered_paths(self) -> tuple[str, ...]:
        """The project paths this object accounts for as documents; one ending in `/` covers all below it."""
        return ()

    def said(self) -> tuple:
        """(field, value) of each value the object prints as a sentence where a guide or page holds it."""
        return ()

    def prose(self) -> list[str]:
        return [self.text] if isinstance(self.text, str) else list(self.text)

    def entry_files(self) -> tuple[str, list[str]]:
        """(how it names them, the project files this object is why they count as used): the tests it names."""
        return "a test of", [
            posixpath.normpath(t.partition("::")[0]) for t in tests_of(self)
        ]


@dataclasses.dataclass(eq=False, repr=False, kw_only=True)
class CodeObject(KnowledgeObject):
    """An object that describes code: it cannot be created until its class says how it is checked against the code."""

    @abstractmethod
    def check(self) -> list[str]: ...


def resolve(value):
    return (
        value()
        if callable(value) and not isinstance(value, (type, KnowledgeObject))
        else value
    )


def many(value) -> tuple:
    """A field that holds one item or a tuple of them, as a tuple."""
    return tuple(value) if isinstance(value, (tuple, list)) else (value,)


def say(reason) -> str:
    """A reason as a sentence: a string as written, an object as its summary, which is how a guide's wording rests on a
    requirement or a fact instead of restating it."""
    return (
        reason
        if isinstance(reason, str)
        else cast(KnowledgeObject, resolve(reason)).summary
    )


def classes(base: type = KnowledgeObject):
    for sub in base.__subclasses__():
        yield sub
        yield from classes(sub)


def tests_of(obj: KnowledgeObject) -> tuple:
    """The tests an object names: it carries tests when its class declares a `tests` field."""
    declared = any(f.name == "tests" for f in dataclasses.fields(obj))
    return tuple(getattr(obj, "tests")) if declared else ()


def sentence_problem(text: str) -> str | None:
    """Why a string is not one sentence short enough to hold, or None."""
    if "\n" in text:
        return "holds a line break; make it a tuple of sentences"
    if len(text) > LIMIT:
        return f"{len(text)} characters, over {LIMIT}; say less, or make it a tuple of sentences"
    if _BREAK.search(text):
        return "holds more than one sentence; make it a tuple of sentences"
    return None
