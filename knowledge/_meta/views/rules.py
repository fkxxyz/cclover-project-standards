"""Rules as the views print them: full entries with their why, grouped under the requirements they keep true."""

from ..graph import Graph
from ..schema.architecture import Command
from .needs import reached, text


def entries(rules: list) -> list[str]:
    """Each rule's entry: its first line as an item, the rest indented beneath it."""
    out: list[str] = []
    for obj in rules:
        lines = obj.entry()
        if isinstance(obj, Command):
            lines = [f"[{obj.line}] {lines[0]}", *lines[1:]]
        if lines:
            out += ["- " + lines[0], *("  " + line for line in lines[1:])]
    return out


def rule_groups(graph: Graph, rules: list) -> list[tuple]:
    """Rules sharing one set of kept requirements, those sets sorted by requirement name, none last."""
    groups: dict = {}
    for rule in rules:
        reqs = tuple(sorted(reached(graph, rule), key=graph.name_of.__getitem__))
        groups.setdefault(reqs, []).append(rule)
    ordered = sorted(
        groups.items(),
        key=lambda item: (
            not item[0],
            tuple(graph.name_of[req] for req in item[0]),
        ),
    )
    return ordered


def grouped_rules(graph: Graph, rules: list) -> list[str]:
    """Each rule once under the summaries of the requirements it keeps true, or in one last group reaching none."""
    out: list[str] = []
    for reqs, group in rule_groups(graph, rules):
        if not reqs:
            out.append(f"- Rules that reach no requirement ({len(group)})")
        else:
            out.append("- " + "; ".join(text(req) for req in reqs))
        out += ["  " + line for line in entries(group)]
    return out


def rule_lines(graph: Graph, rules: list, heading: str) -> list[str]:
    """A section of rules, each printed in full."""
    return [f"{heading} ({len(rules)})", *entries(rules)]


def rules_lines(graph: Graph, path: str, matched: list, prefix: str = "") -> list[str]:
    """The rules naming a file, under the requirements they keep true, each printed in full."""
    selected = [
        r
        for r in matched
        if not prefix
        or graph.name_of[r] == prefix
        or graph.name_of[r].startswith(prefix + ".")
    ]
    heading = [f"### Rules naming {path} ({len(selected)})"]
    if not selected:
        return [*heading, "(none)"]
    return [*heading, *grouped_rules(graph, selected)]
