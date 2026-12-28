"""Files and guidance: hand-written documents, rendered files, guides and their sections, and cited places."""

import itertools
import re
from abc import abstractmethod
from pathlib import Path

from ..core.element import item_problems, run_kind, unsayable
from ..core.files import missing_path
from ..core.model import (
    APPLIES_TO,
    COMPOSITION,
    RESTS_ON,
    TRACE,
    CodeObject,
    KnowledgeObject,
    many,
    resolve,
    say,
)
from ..core.runtime import ROOT, current_graph, objects, runner_command, scanned
from .architecture import Debt, Decision
from .governance import Placement, Rule, Standard
from .requirements import Agent, Situation, User

BRIEFING_RULE = (
    "Never cut its output, or a subcommand's, with `head`, `tail`, `grep`, `sed`, `awk`, `cut`, `less` or any partial read: "
    "a cut leaves no mark, and work from an incomplete map is where a project's loss of control starts."
)  # the one sentence every project's AGENTS.md carries beside the briefing command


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
        found = missing_path(self.path)
        reasons = [resolve(b) for b in many(self.because)]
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
        """Prose still to leave is counted until it is gone."""
        reasons = [resolve(b) for b in many(self.because)]
        is_debt = any(isinstance(r, Debt) for r in reasons)
        if not self.unmigrated and not is_debt:
            return (
                []
            )  # whether its reason is its own takes the other documents: see checks/reasons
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

    def covered_paths(self):
        path = Path(self.path).as_posix().rstrip("/")
        return (path, path + "/") if path else (path,)

    def cite(self, whole):
        return f"`{self.path}`"

    def run_kind(self):
        return Route

    def said(self):
        return _entries("when", many(self.when))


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

    def covered_paths(self):
        return (Path(self.path).as_posix(),)

    def cite(self, whole):
        return f"`{self.path}`"

    def check(self):
        cmd = runner_command()
        file = ROOT / self.path
        if not file.exists():
            return [f"{self.path} is missing: run `{cmd} render`"]
        if file.read_text(encoding="utf-8") != self.render():
            return [
                f"{self.path} differs from its objects: edit the objects, then run `{cmd} render`"
            ]
        return []


def compose(whole, number: int | None = None) -> str:
    """A guide's or a page's Markdown: its title, its summary and why, then its sections in the order they were created.
    A guide's sections whose `opens` names a condition are one line each, opened by `guide <name>.<n>`; `number` prints
    that section alone, its own sub-sections folded the same way."""
    if number is not None:
        section = _numbered(whole)[number - 1]
        return (
            "\n".join(
                [f"# {whole.title}", *section.lines(whole, 2, section_numbers(whole))]
            )
            + "\n"
        )
    front = [f"{key}: {value}" for key, value in getattr(whole, "front", ())]
    out = (["---", *front, "---", ""] if front else []) + [f"# {whole.title}", ""]
    out += (
        ["Read when: " + " ".join(map(say, many(whole.when))), ""]
        if isinstance(whole, Guide)
        else []
    )
    out += [" ".join(map(say, (whole.summary,) + tuple(whole.why)))]
    numbers = section_numbers(whole) if isinstance(whole, Guide) else None
    for section in sections_of(whole):
        if numbers is not None and section.opens:
            out += ["", section.opening(whole, numbers)]
        else:
            out += section.lines(whole, 2, numbers)
    return "\n".join(out) + "\n"


class Guide(KnowledgeObject):
    """Guidance for one moment of a task. Only agents read it, so it is never a file: `guide <name>` prints it, the name
    being the last part of its own. The summary says what it holds and `when` the situations it serves; its sections are
    the Section objects whose `of` is this guide."""

    question = "What must an agent do at one moment of a task, and why?"
    reasoned = "serves"  # a guide exists for the need it serves
    grounded = True
    anywhere = True
    relations = {"when": APPLIES_TO, "why": RESTS_ON, "serves": RESTS_ON}
    title: str
    when: object  # one Situation or a tuple of them
    why: tuple = ()  # why the guidance exists, printed under the title
    serves: tuple = ()  # who needs the guidance, never printed

    def cite(self, whole):
        return f"`guide {guide_name(self)}`"

    def run_kind(self):
        return Route

    def said(self):
        return _entries("when", many(self.when)) + _entries("why", self.why)

    def check(self):
        found = _said_problems(self)
        if not any(
            isinstance(resolve(w), (Situation, User, Agent)) for w in many(self.when)
        ):
            found.append("`when` names no situation, user or agent")
        return found

    def markdown(self, number: int | None = None) -> str:
        return compose(self, number)


class Page(Generated):
    """A tracked file composed of sections like a guide, for a reader that cannot run a command: a framework that loads
    it by its path, or a person."""

    question = (
        "Which file does a framework load or a person read, and what does it say?"
    )
    title: str
    why: tuple = ()
    relations = {"why": RESTS_ON, "serves": RESTS_ON}
    front: (
        tuple
    ) = ()  # (key, value) pairs written as YAML front matter, such as a skill's name and description
    serves: tuple = ()  # what an agent given this file is taken through, never printed

    def said(self):
        return _entries("why", self.why)

    def check(self):
        # A page that cannot be composed has nothing to compare its file with.
        return _said_problems(self) if unprintable(self) else super().check()

    def render(self) -> str:
        return compose(self)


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
    opens: str = (
        ""  # the condition under which a reader opens it, as a phrase; a guide shows it as one line until then
    )

    def said(self):
        return (("opens", self.opens),) if self.opens else ()

    def whole(self) -> "Guide | Page":
        return self.of if isinstance(self.of, (Guide, Page)) else self.of.whole()

    def lines(self, whole, level: int, numbers: dict | None = None) -> list[str]:
        for i, item in enumerate(self.items):
            for problem in item_problems(f"items[{i}]", item):
                raise TypeError(f"{current_graph().name_of[self]}: {problem}")
        out = ["", f"{'#' * level} {self.summary}"]
        for kind, run in itertools.groupby(map(resolve, self.items), run_kind):
            out.append("")
            out += kind.render_run(list(run), whole)
        for section in sections_of(self):
            if numbers is not None and section.opens:
                out += ["", section.opening(whole, numbers)]
            else:
                out += section.lines(whole, level + 1, numbers)
        return out

    def opening(self, whole, numbers: dict) -> str:
        """The one line a reader meets for a section it opens on a condition."""
        return f"- {self.summary}: open when {self.opens}; `guide {guide_name(whole)}.{numbers[self]}`"

    def check(self):
        return [
            p
            for i, item in enumerate(self.items)
            for p in item_problems(f"items[{i}]", item)
        ]

    def cite(self, whole):
        home = self.whole()
        if home is whole:
            return f'"{self.summary}"'
        return f'{home.cite(whole)}, "{self.summary}"'


class Anchor(CodeObject):
    """A heading, or the bold opening of a paragraph, in a file written by hand: what an object cites there. A leading
    number such as `2. ` is not part of the summary."""

    question = "Which place in a hand-written file is cited?"
    collect = True  # an anchor nothing cites leaves
    anywhere = True
    file: str  # under the project root; the summary is the heading or the paragraph's opening words

    def cite(self, whole):
        return f'`{self.file}`, "{self.summary}"'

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


def section_numbers(whole) -> dict:
    """Each section of a guide, every level, numbered in the order a reader walks them: `guide <name>.<n>` opens it."""
    order: list = []

    def walk(parent):
        for section in sections_of(parent):
            order.append(section)
            walk(section)

    walk(whole)
    return {section: i for i, section in enumerate(order, 1)}


def _numbered(whole) -> list:
    numbers = section_numbers(whole)
    return sorted(numbers, key=numbers.__getitem__)


def sections_of(whole) -> list:
    return scanned(
        ("sections", whole),
        lambda: sorted(
            (o for o in objects() if isinstance(o, Section) and o.of is whole),
            key=lambda o: o.creation_order(),
        ),
    )


def _entries(field: str, values) -> tuple:
    return tuple((f"{field}[{i}]", v) for i, v in enumerate(values))


def _said_problems(obj) -> list[str]:
    return [p for field, value in obj.said() for p in unsayable(field, value)]


def unprintable(whole) -> list[str]:
    """Why a guide or a rendered file cannot be composed: its own problems and those of every section in it."""
    found = _said_problems(whole)
    for section in sections_of(whole):
        found += Section.check(section) + unprintable(section)
    return found


class Route:
    """The kind of a guide or a document placed among a section's items: a run of them is a table of what to read when."""

    @staticmethod
    def render_run(run, whole):
        rows: dict = (
            {}
        )  # one row per situation, in the order the run first reaches it, naming everything read in it
        for r in run:
            for w in map(resolve, many(r.when)):
                rows.setdefault(w, []).append(r.cite(whole))
        return ["| When | Read |", "| --- | --- |"] + [
            f"| {say(w)} | {', '.join(reads)} |" for w, reads in rows.items()
        ]


def guide_name(guide: Guide) -> str:
    """The name a guide is asked for and cited by."""
    return current_graph().name_of[guide].rsplit(".", 1)[-1]


GOVERNANCE_CLASSES = (Standard, Placement, Rule, Generated, Document)
