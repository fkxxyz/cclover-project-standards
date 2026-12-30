"""Files and guidance: hand-written documents, rendered files, guides and their sections, and cited places."""

import itertools
import re
from abc import abstractmethod
from pathlib import Path

from ..core.element import item_problems, item_value_problems, run_kind, unsayable
from ..core.elements import Source
from ..core.files import missing_path, project_files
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
from .architecture import Decision, Module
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
    because: object = ()  # Decision: why the file stays hand-written prose

    def check(self):
        found = missing_path(self.path)
        reasons = [resolve(b) for b in many(self.because)]
        if not any(isinstance(r, Decision) for r in reasons):
            found.append(
                f"{self.path}: requires a Decision in `because` explaining why it stays hand-written prose"
            )
        return found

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
    of: "Guide | Page | Module | Section"
    items: (
        tuple
    ) = ()  # sentences and elements, rendered in order: runs of one kind form a paragraph, list or table
    opens: str = (
        ""  # the condition under which a reader opens it, as a phrase; a guide shows it as one line until then
    )

    def said(self):
        return (("opens", self.opens),) if self.opens else ()

    def whole(self) -> "Guide | Page | Module":
        return (
            self.of if isinstance(self.of, (Guide, Page, Module)) else self.of.whole()
        )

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
        if isinstance(whole, Module):
            return f"- {self.summary}: open when {self.opens}; `{runner_command()} area {current_graph().name_of[whole]} guide.{numbers[self]}`"
        return f"- {self.summary}: open when {self.opens}; `guide {guide_name(whole)}.{numbers[self]}`"

    def render_problems(self) -> list[str]:
        return [
            p
            for i, item in enumerate(self.items)
            for p in item_problems(f"items[{i}]", item)
        ]

    def check(self):
        found = self.render_problems()
        for i, item in enumerate(self.items):
            found += item_value_problems(f"items[{i}]", item)
        home = self.whole()
        if isinstance(home, Module):
            graph = current_graph()
            inside = graph.within(home)
            for field, src in section_sources(self):
                norm = src.norm_path()
                target = ROOT / norm
                if not norm or not target.exists():
                    continue
                if target.is_file():
                    if graph.owner(norm) not in inside:
                        found.append(
                            f"{field}: `{src.path}` does not belong to {graph.name_of[home]}"
                        )
                elif target.is_dir():
                    dir_files = [p for p in project_files() if p.startswith(norm + "/")]
                    if dir_files and not all(
                        graph.owner(p) in inside for p in dir_files
                    ):
                        found.append(
                            f"{field}: `{src.path}` does not belong to {graph.name_of[home]}"
                        )
        return found

    def cite(self, whole):
        home = self.whole()
        if home is whole:
            return f'"{self.summary}"'
        if isinstance(home, Module):
            return f'`area {current_graph().name_of[home]} guide`, "{self.summary}"'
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


def numbered_sections(whole) -> list:
    numbers = section_numbers(whole)
    return sorted(numbers, key=numbers.__getitem__)


_numbered = numbered_sections


def guide_directory(area: Module) -> list[str]:
    """Compact guide heading and section lines for a module's first-screen view."""
    sections = sections_of(area)
    if not sections:
        return []
    name, cmd = current_graph().name_of[area], runner_command()
    numbers = section_numbers(area)
    noun = "section" if len(sections) == 1 else "sections"
    return [
        "",
        f"### Guide ({len(sections)} {noun}), open with `{cmd} area {name} guide`",
        *[s.opening(area, numbers) if s.opens else f"- {s.summary}" for s in sections],
    ]


def guide_arg(arg: str | None, prefix: str) -> tuple[bool, int | None]:
    """(is_guide_query, optional_section_number) from `area <module> [arg] [prefix]`."""
    if arg == "guide":
        if not prefix:
            return True, None
        if not prefix.isdecimal():
            raise SystemExit(f"invalid section number: {prefix}")
        return True, int(prefix)
    if arg is not None and arg.startswith("guide."):
        tail = arg.split(".", 1)[1]
        if not tail.isdecimal():
            raise SystemExit(f"invalid section number: {tail}")
        return True, int(tail)
    return False, None


def compose_module(
    area: Module, scenarios: list, number: int | None = None
) -> list[str]:
    """What `area <module> guide[.<n>]` prints: the module's guide sections and any scenarios involving it."""
    graph = current_graph()
    name = graph.name_of[area]
    sections = sections_of(area)
    if not sections:
        raise SystemExit(f"no guide for {name}")
    numbers = section_numbers(area)
    if number is not None:
        ordered = numbered_sections(area)
        if not 1 <= number <= len(ordered):
            raise SystemExit(
                f"no section {number} in {name} guide: it has {len(ordered)}"
            )
        return [f"# Guide: {name}", *ordered[number - 1].lines(area, 2, numbers)]
    out = [f"# Guide: {name}", "", " ".join([area.summary, *area.prose()])]
    for section in sections:
        if section.opens:
            out += ["", section.opening(area, numbers)]
        else:
            out += section.lines(area, 2, numbers)
    if scenarios:
        cmd = runner_command()
        out += [
            "",
            f"## Scenarios ({len(scenarios)}), open each with `{cmd} show <name>`",
            *[f"- {graph.name_of[s]}: {s.summary}" for s in scenarios],
        ]
    return out


def section_sources(section: Section) -> list[tuple[str, Source]]:
    """Every (field, Source) placed directly in `section.items` or cited in an item's `see`."""
    found: list[tuple[str, Source]] = []
    for i, raw in enumerate(section.items):
        item = resolve(raw)
        if isinstance(item, Source):
            found.append((f"items[{i}]", item))
        try:
            see = resolve(getattr(item, "see", None))
            targets = [] if see is None else [resolve(t) for t in many(see)]
        except Exception:
            targets = []
        for target in targets:
            if isinstance(target, Source):
                found.append((f"items[{i}].see", target))
    return found


def module_sources(whole) -> list[Source]:
    """Every `Source` inside the sections beneath `whole`, recursively."""
    found: list[Source] = []
    for section in sections_of(whole):
        found += [src for _, src in section_sources(section)]
        found += module_sources(section)
    return found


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
        found += section.render_problems() + unprintable(section)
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
