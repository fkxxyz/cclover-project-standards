"""Failures grouped by kind: one line per message template, and a kind opened as a folded name tree."""

import re

from ..core.runtime import NODE_LIMIT
from ..graph import Graph
from .tree import node as tree_node

PATH = re.compile(
    r"(?<![\w./-])(?:[\w.-]+/)+[\w./:-]+|\b[\w-]+\.(?:py|ts|md|txt|json|yaml|yml|toml)\b"
)
NUMBER = re.compile(r"(?<![A-Za-z0-9_])\d+(?![A-Za-z0-9_])")
CLASSES = re.compile(r"\(<n> [A-Z][A-Za-z]+(?:, <n> [A-Z][A-Za-z]+)*\)")


class Group:
    """One kind of failure: its number, its message template, and the failures in it."""

    def __init__(self, index: int, message: str, items: list):
        self.index = index
        self.message = message
        self.items = items

    @property
    def count(self) -> int:
        return len(self.items)

    def names(self) -> list[str]:
        """Up to three distinct object names in the group."""
        return sorted({subject for subject, _ in self.items})[:3]


def _normalize(problem: str, names: list[str]) -> str:
    """The message apart from object-specific names, paths, numbers and class counts."""
    text = problem
    for name in names:
        if name in text:
            text = text.replace(name, "<name>")
    text = PATH.sub("<path>", text)
    text = NUMBER.sub("<n>", text)
    return CLASSES.sub("(<classes>)", text)


def failure_groups(graph: Graph, found: list) -> list[Group]:
    """Failures grouped by message template, most frequent first, then by message."""
    names = sorted(graph.name_of.values(), key=len, reverse=True)
    grouped: dict[str, list] = {}
    for subject, problem in found:
        key = _normalize(problem, names)
        grouped.setdefault(key, []).append((subject, problem))
    ordered = sorted(grouped.items(), key=lambda item: (-len(item[1]), item[0]))
    # a kind of one has nothing to generalise, so its message keeps its names and numbers
    return [
        Group(i, items[0][1] if len(items) == 1 else message, items)
        for i, (message, items) in enumerate(ordered, 1)
    ]


def group_line(group: Group, bullet: bool = False) -> str:
    """One line: its number, count, message and up to three names."""
    names = group.names()
    tail = f" (first: {', '.join(names)})" if names else ""
    line = f"{group.index}. {group.count} {group.message}{tail}"
    if group.count == 1:
        line = f"{group.index}. {group.message} ({names[0]})"
    return f"- {line}" if bullet else line


def header(groups: list[Group], total: int, cmd: str) -> str:
    noun = "kind" if len(groups) == 1 else "kinds"
    return f"{total} failing in {len(groups)} {noun}; `{cmd} check <n>` opens one."


def check_text(
    graph: Graph, found: list, warned: list, cmd: str, closing: list[str]
) -> str:
    """What `check` prints: the plain list while it fits, otherwise one line per failure kind."""
    plain = [f"{subject}: {problem}" for subject, problem in found]
    plain += [f"warning: {subject}: {note}" for subject, note in warned]
    plain += closing
    if len("\n".join(plain)) <= NODE_LIMIT:
        return "\n".join(plain) if plain else "clean"
    groups = failure_groups(graph, found)
    lines = [header(groups, len(found), cmd)] if groups else []
    lines += [group_line(group) for group in groups]
    warning_lines = [f"warning: {subject}: {note}" for subject, note in warned]
    if len("\n".join([*lines, *warning_lines, *closing])) > NODE_LIMIT:
        warning_groups = failure_groups(graph, warned)
        warning_lines = [f"warning: {group_line(group)}" for group in warning_groups]
    lines += warning_lines + closing
    return "\n".join(lines)


def kind_lines(graph: Graph, group: Group, cmd: str, prefix: str = "") -> list[str]:
    """A failure kind in full, folded as a name tree like other listings."""
    heading = [f"## {group.count} {group.message}"]
    entries = [(subject, problem) for subject, problem in group.items]
    return tree_node(heading, entries, f"{cmd} check {group.index}", prefix)[0]
