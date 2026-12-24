"""Commands stay owned and named truly: each is cited by a guide or page, and no knowledge string runs one differently."""

import dataclasses
import re
import subprocess
import sys

from ..core.elements import Code
from ..core.files import is_project_file, is_project_module
from ..core.model import KnowledgeObject
from ..core.runtime import COMMANDS, PACKAGE, ROOT, Project, scanned
from ..graph import Graph
from ..schema.architecture import Command, flags_of, leading_words
from ..schema.documents import Guide, Page, Section

_SPAN = re.compile(r"`([^`]+)`")
_SEPARATOR = re.compile(r"\||&&|;|\s#")  # where a shell ends one command


def command_problems(graph: Graph, project: Project, obj) -> list[str]:
    """What is wrong with an object as a command, and with the commands its strings write."""
    found = []
    if isinstance(obj, Command) and not any(
        isinstance(o, (Guide, Page, Section)) for o in graph.inn[obj]
    ):
        found.append(
            "no guide or page cites it: place it where the command is written, or delete it"
        )
    declared = _declared(graph)
    for field in dataclasses.fields(obj):
        for where, text, is_code in _written(getattr(obj, field.name), field.name):
            runs = [(text.strip(), True)] if is_code else []
            for run, is_line in runs + [(s, False) for s in _SPAN.findall(text)]:
                first = _SEPARATOR.split(run)[0].strip()
                if is_line or not _only_names(_words(first)):
                    found += [
                        f"{where}: {p}" for p in _run_problems(first, declared, project)
                    ]
    return found


def _written(value, field: str, code: bool = False):
    """(path, string, whether it is a line of code) of every string in a field, skipping the objects it references."""
    if isinstance(value, str):
        yield field, value, code
    elif isinstance(value, (list, tuple)):
        for i, item in enumerate(value):
            yield from _written(item, f"{field}[{i}]", code)
    elif dataclasses.is_dataclass(value) and not isinstance(
        value, (type, KnowledgeObject)
    ):
        for f in dataclasses.fields(value):
            inner = isinstance(value, Code) and f.name == "lines"
            yield from _written(getattr(value, f.name), f"{field}.{f.name}", inner)


def _words(text: str) -> list[str]:
    words = text.split()
    if words and words[0] == "python3":
        words[0] = "python"
    return words


def _prefixes(words: list[str]):
    """Every way the words start, shortest first."""
    return (tuple(words[:n]) for n in range(1, len(words) + 1))


def _program(words: list[str]) -> list[str]:
    """What a command line runs: its first word, with the module or file an interpreter is given."""
    if words[:2] == ["python", "-m"]:
        return words[:3]
    return words[:2] if words[0] == "node" else words[:1]


def _is_own(program: list[str]) -> bool:
    """Whether the program is the project's: its file, or a module or script of its own that an interpreter is given."""
    if program[:2] == ["python", "-m"]:
        return len(program) == 3 and is_project_module(program[2])
    return is_project_file(program[-1])


def _only_names(words: list[str]) -> bool:
    """Whether a mention names a program of the project's, at most with an ellipsis for what it takes, and runs nothing."""
    program = _program(words)
    return (
        bool(words)
        and _is_own(program)
        and all(w in ("...", "…") for w in words[len(program) :])
    )


@dataclasses.dataclass(frozen=True)
class _Declared:
    """The declared commands, arranged so that a run is looked up by how it starts instead of compared with each one."""

    by_lead: dict  # the words a command line starts with -> the lines that start so
    own: set  # the programs of the project's own that a command runs
    families: set  # of a program from outside, what a command names between the program and its last leading word

    def guards(self, words: list[str]) -> bool:
        """Whether a run that matches no declared command must be one. Every run of the project's own program must; of
        a program from outside, only one of a family some command names below the program itself.
        """
        return tuple(_program(words)) in self.own or any(
            start in self.families for start in _prefixes(words)
        )


def _declared(graph: Graph) -> _Declared:
    def scan():
        declared = _Declared({}, set(), set())
        for line in (o.line for o in graph.objs if isinstance(o, Command)):
            words = _words(line)
            if not words:
                continue
            lead = tuple(_words(" ".join(leading_words(line))))
            if lead:
                declared.by_lead.setdefault(lead, []).append(line)
            program = _program(words)
            if _is_own(program):
                declared.own.add(tuple(program))
            elif len(lead[:-1]) > len(program):
                declared.families.add(lead[:-1])
        return declared

    return scanned("declared commands", scan)


def _listed_commands() -> set:
    """The commands the project's own `help` lists, those its package adds beside the meta-code's included."""

    def scan():
        try:
            done = subprocess.run(
                [sys.executable, "-m", PACKAGE, "help"],
                cwd=ROOT,
                capture_output=True,
                text=True,
                encoding="utf-8",
                timeout=10,
            )
        except subprocess.TimeoutExpired:
            return set()
        return set(re.findall(r"^([\w-]+)[ :]", done.stdout, re.M))

    return scanned("listed commands", scan)


def _run_problems(run: str, declared: _Declared, project: Project) -> list[str]:
    words = _words(run)
    if not words:
        return []
    matching = [
        line for start in _prefixes(words) for line in declared.by_lead.get(start, ())
    ]
    if matching:
        known = {f for line in matching for f in flags_of(line)}
        return [
            f"`{run}` uses `{flag}`, which no Command it matches has"
            for flag in flags_of(run)
            if flag not in known
        ]
    own = _words(project.command)
    if words[: len(own)] == own:
        name = next(iter(words[len(own) :]), "")
        if name and not name.startswith(("-", "<", "[")) and name not in COMMANDS:
            # a command of the project's own reads its flags itself
            if name in _listed_commands():
                return []
            return [f"`{run}` names no knowledge command `{name}`: `help` lists them"]
        return [
            f"`{run}` uses `{flag}`, which no knowledge command takes"
            for flag in flags_of(run)
        ]
    if declared.guards(words):
        return [
            f"`{run}` runs `{' '.join(_program(words))}` but starts like no Command declared for it: correct it, or declare it"
        ]
    return []
