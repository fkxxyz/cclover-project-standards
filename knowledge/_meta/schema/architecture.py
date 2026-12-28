"""The software architecture: constraints, actors, strategies, modules and what else arc42 asks for."""

import re
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import cast

from ..core.elements import Rejected
from ..core.files import glob_match, missing_path, project_files
from ..core.imports import command_files
from ..core.model import (
    COMPOSITION,
    RESTS_ON,
    SATISFY,
    TRACE,
    USE,
    CodeObject,
    KnowledgeObject,
    many,
    resolve,
)
from ..core.runtime import ROOT, current_graph, scanned
from .requirements import Criterion, Feature, Goal, Quality, Story


class Constraint(KnowledgeObject):
    question = "What may the design not choose freely, and why?"
    chapter = (2,)
    collect = True  # a constraint nothing rests on constrains nothing
    reasoned = "because"
    anywhere = True
    relations = {"because": RESTS_ON}
    because: tuple
    why: str = ""  # optional: how the requirement it names would fail without it
    tests: tuple = ()


class Topic(KnowledgeObject):
    """A concern a change touches, holding the requirements that bind it and when a change reads them."""

    question = (
        "Which requirements does one concern bind, and when does a change read them?"
    )
    anywhere = True  # belongs to no module: it points across the requirements it groups
    relations = {"holds": TRACE}
    holds: tuple

    def check(self):
        allowed = (Goal, Quality, Feature, Story, Criterion, Constraint)
        return [
            f"holds {type(item).__name__}, which is not a requirement or constraint"
            for item in map(resolve, many(self.holds))
            if not isinstance(item, allowed)
        ]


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
    grounded = True
    anywhere = True
    relations = {"because": RESTS_ON}
    because: tuple
    why: str = ""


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
    entries: tuple = (
        ()
    )  # globs of the code files its code loads by name, a framework loads or a tool reads as its config

    def owns(self, path: str) -> int:
        """How specifically this module claims a project-relative path: 0 when it does not, otherwise a longer claim is more
        specific. A class that names paths overrides this; `where` answers with the module that claims a path most.
        """
        return 0

    def entry_files(self):
        return "`entries` of", [
            p for p in project_files() if any(glob_match(p, g) for g in self.entries)
        ]


class _CommandBlock:
    """What renders a run of commands among a section's items: one code block."""

    @staticmethod
    def render_run(run, whole):
        return ["```bash", *(c.line for c in run), "```"]


class Command(CodeObject):
    """What a module provides to be run. A guide or page cites it where it would write the command."""

    question = "Which command does a module provide, and how is it typed?"
    chapter = (5,)
    relations = {"of": COMPOSITION}
    of: "Module"
    line: str  # as it is typed, each placeholder written `<name>`

    def tag(self):
        return self.line

    def entry_files(self) -> tuple[str, list[str]]:
        return "the line of", command_files(self.line)

    def cite(self, whole):
        return f"`{self.line}`"

    def run_kind(self):
        return _CommandBlock


def flags_of(text: str) -> list[str]:
    """The `--flag` names a command line carries, each once."""
    return list(
        dict.fromkeys(re.findall(r"(?<![\w-])--[A-Za-z0-9][\w-]*", text, re.ASCII))
    )


def leading_words(line: str) -> list[str]:
    """A command line's words up to its first flag, placeholder or optional part: what every use of it starts with.
    The `-m` that gives Python its module is part of the program, not a flag.
    """
    words = []
    for word in line.split():
        module = word == "-m" and words in (["python"], ["python3"])
        if not module and word.startswith(("-", "[")) or "<" in word:
            break
        words.append(word)
    return words


def _help_of(words: tuple, timeout: float = 10):
    """(exit status, output) of the words run with `--help` in the project's root, or why there is none."""
    try:
        done = subprocess.run(
            [*words, "--help"],
            cwd=ROOT,
            stdin=subprocess.DEVNULL,
            capture_output=True,
            text=True,
            errors="replace",
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return "did not end within 10 s"
    except OSError:
        return "cannot run"
    return done.returncode, done.stdout + done.stderr


class HelpCommand(Command):
    """A command verified through its help: the line's leading words run with `--help`, so declare one only for a
    program that answers `--help` by printing, as one that ignores the flag would really run. A subclass may check more.
    """

    def check(self):
        line = self.line
        words = tuple(leading_words(line))
        if not words:
            return [f"`{line}` starts with no program to run"]
        found = scanned(("help", words), lambda: _help_of(words))
        asked = f"`{' '.join(words)} --help`"
        if isinstance(found, str):
            return [f"{asked} {found}, so `{line}` is not verified"]
        status, output = found
        if status != 0:
            ended = f"exits {status}" if status > 0 else "was killed"
            return [f"{asked} {ended}, so `{line}` is not verified"]
        shown = flags_of(output)
        return [
            f"{asked} names no `{flag}`, which `{line}` uses"
            for flag in flags_of(line)
            if flag not in shown
        ]


def run_help_together(commands: list[HelpCommand], limit: float | None) -> None:
    """A head start on their checks: runs the helps at once and keeps only those that succeeded within the limit. Any
    other runs again inside its check, alone, so that load fails no slow help."""
    asked = list(dict.fromkeys(tuple(leading_words(c.line)) for c in commands))
    asked = [words for words in asked if words]
    if not asked:
        return
    timeout = 10 if limit is None else min(10, limit)
    with ThreadPoolExecutor(8) as pool:
        runs = pool.map(lambda words: _help_of(words, timeout), asked)
        for words, found in zip(asked, runs):
            if not isinstance(found, str) and found[0] == 0:
                scanned(("help", words), lambda found=found: found)


class Scenario(KnowledgeObject):
    question = "How do the parts interact at runtime in an important case?"
    chapter = (6,)
    reasoned = "serves"
    grounded = True
    relations = {"involves": RESTS_ON, "serves": RESTS_ON}
    involves: tuple
    serves: tuple = ()  # the criteria or qualities this runtime interaction exists for
    tests: tuple = ()

    def check(self):
        names = current_graph().name_of
        return [
            f"serves {names[t]}: a Scenario's `serves` names only a Criterion or Quality"
            for t in map(resolve, many(self.serves))
            if isinstance(t, KnowledgeObject)
            and not isinstance(t, (Criterion, Quality))
        ]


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
    grounded = True
    relations = {"because": RESTS_ON}
    rule: str
    because: tuple
    why: str = ""
    tests: tuple = ()

    def prose(self):
        return [self.rule] + super().prose()

    def binding(self):
        return [self.rule]

    def entry(self):
        return [
            *self.binding(),
            *([f"why: {self.why}"] if self.why.strip() else []),
        ]


class Decision(KnowledgeObject):
    question = "What was chosen, among which options, and because of which premises?"
    chapter = (9,)
    collect = True
    acyclic = True
    reasoned = "because"
    grounded = True
    relations = {"because": RESTS_ON, "options": TRACE}
    because: tuple
    options: tuple
    why: str = ""
    tests: tuple = ()

    def check(self):
        found = []
        for i, raw in enumerate(self.options):
            option = resolve(raw)
            if isinstance(option, str):
                found.append(
                    f"options[{i}] is a plain string: write Rejected(option, why) with why it lost, or reference the object"
                )
            elif isinstance(option, Rejected) and not option.why.strip():
                found.append(f"options[{i}] is a Rejected with no why: say why it lost")
        return found

    def binding(self):
        rejected = [
            (
                o
                if isinstance(o, str)
                else (
                    o.option
                    if isinstance(o, Rejected)
                    else cast(KnowledgeObject, resolve(o)).summary
                )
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
        return missing_path(self.material)

    def covered_paths(self):
        material = Path(self.material)
        # the entry's own directory: beside `topic.md` the directory `topic/`, around `topic/README.md` that directory
        home = (
            material.parent
            if material.name == "README.md"
            else material.with_suffix("")
        )
        return (material.as_posix(), home.as_posix() + "/")


def root_of(module: Module) -> Module:
    while module.parent is not None:
        module = module.parent
    return module


def above(module: Module) -> list[Module]:
    """The modules that contain this one, nearest first."""
    out = []
    while module.parent is not None:
        module = module.parent
        out.append(module)
    return out
