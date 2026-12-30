"""A module as one node: its header, its actors, its requirements as a numbered tree, its counted objects and parts;
`where` names the file, the modules of its chain and the rules that name it, and `area` and `where` open each numbered
requirement.
"""

import re
from collections import Counter

from ..core.model import classes, resolve
from ..core.runtime import NODE_LIMIT, runner_command, scanned
from ..graph import Graph
from ..schema.architecture import Actor, Debt, Module, Scenario, above
from ..schema.documents import Section, compose_module, guide_arg, guide_directory
from ..schema.requirements import Feature, Need, Story
from .needs import (
    children_of,
    criteria_of,
    needs_under,
    reached,
    root_of,
    satisfied,
    stories_under,
    text,
)
from .rules import rule_lines, rules_lines
from .tree import node as tree_node

NAMELESS = "(whole system)"
NUMBER = re.compile(
    r"^\d+(?:\.\d+)*$"
)  # a numbered requirement of a node: `1`, or `1.2` beneath it


def _count(n: int, noun: str, plural: str = "") -> str:
    return f"{n} {noun if n == 1 else plural or noun + 's'}"


_SKIP = (Need, Module, Actor, Section)


def _rules(objs: list) -> list:
    return [o for o in objs if not isinstance(o, _SKIP) and type(o).cascades]


def _counted(objs: list) -> list:
    """Objects counted per class and listed by their class's command instead of listed as rules."""
    return [o for o in objs if not isinstance(o, _SKIP) and not type(o).cascades]


def _strings(obj) -> list[str]:
    out = [obj.summary, *obj.prose(), *obj.binding()]
    for key, value in vars(obj).items():
        if not key.startswith("_"):
            values = value if isinstance(value, (tuple, list)) else [value]
            out += [v for v in values if isinstance(v, str)]
    return out


def _fits(lines: list[str]) -> bool:
    """Whether the printed lines stay within the node limit."""
    return len("\n".join(lines)) <= NODE_LIMIT


def _by_class(objs: list) -> list[tuple[str, list]]:
    groups: dict = {}
    for obj in objs:
        groups.setdefault(type(obj).__name__, []).append(obj)
    return sorted(groups.items())


def _folded(graph: Graph, label: str, modules: list, tail: str) -> str:
    """A module list folded to counts by the modules' parent name, for a node that would not fit the limit."""
    names = [graph.name_of[m] for m in modules]
    groups = Counter(n.rpartition(".")[0] or n for n in names)
    listed = ", ".join(f"{p} ({n})" for p, n in sorted(groups.items()))
    return f"{label} {_count(len(modules), 'module')}: {listed}; {tail}"


class Item:
    """One numbered requirement of a module's node: its number, its requirement, and the children shown beneath it."""

    def __init__(self, req, number: str):
        self.req = req
        self.number = number
        self.children: list[Item] = []


class Node:
    """A module's node: its requirements form a tree of features, refined needs under goals, every requirement the module
    claims and every one its rules rest on, with the lines above them; `items` are the numbered top-level requirements,
    those rules resting on none last (as None).
    """

    def __init__(self, graph: Graph, area: Module):
        self.graph = graph
        self.area = area
        members = [
            o
            for o in graph.objs
            if not isinstance(o, Module) and area in graph.touching(o)
        ]
        self.members = members
        self.scenarios = [o for o in members if isinstance(o, Scenario)]
        self.actors = [o for o in members if isinstance(o, Actor)]
        self.rules = _rules(members)
        self.counted = _counted(members)
        self.own = satisfied(graph, [area])
        self.rested: dict = {}
        self.loose: list = []
        for rule in self.rules:
            found = reached(graph, rule)
            for req in found:
                self.rested.setdefault(req, []).append(rule)
            if not found:
                self.loose.append(rule)
        self.shown = self.own | set(self.rested)
        self.items = self._tree()
        self._lines: list[str] | None = None
        self._children_text: dict = {}
        self._rule_strings: dict = {}

    def strings(self, rule) -> list[str]:
        """The strings of a rule that a file path may name, read once per rule."""
        if rule not in self._rule_strings:
            self._rule_strings[rule] = _strings(rule)
        return self._rule_strings[rule]

    def _tree(self) -> list[Item]:
        graph = self.graph
        roots = sorted(
            {root_of(graph, req) for req in self.shown}, key=graph.name_of.__getitem__
        )
        items = [self._item(req, str(i)) for i, req in enumerate(roots, 1)]
        return [*items, Item(None, str(len(items) + 1))] if self.loose else items

    def _claims(self, req) -> bool:
        """Whether the module claims `req` or a requirement beneath it."""
        return req in self.own or any(
            self._claims(child) for child in children_of(self.graph, req)
        )

    def _item(self, req, number: str) -> Item:
        """A requirement's line and the requirements shown beneath it."""
        item = Item(req, number)
        kids = children_of(self.graph, req)
        expanded = isinstance(req, Feature) and self._claims(req)
        item.children = [
            self._item(child, f"{number}.{i}")
            for i, child in enumerate(kids, 1)
            if expanded or self._contains(child)
        ]
        return item

    def _contains(self, req) -> bool:
        """Whether the module claims `req` or a rule of this module rests on it or on a need beneath it."""
        return self._claims(req) or bool(self._rules_under(req))

    def numbered(self) -> int:
        """How many numbered requirements the node's tree holds."""
        return sum(item.req is not None for item in self.items)

    def numbers(self) -> list[str]:
        """Every number the node opens, a feature's children's included, in the order they are printed."""
        out: list[str] = []

        def walk(items):
            for item in items:
                out.append(item.number)
                walk(item.children)

        walk(self.items)
        return out

    def _rules_under(self, req) -> list:
        """Every distinct rule resting on `req` or on a requirement beneath it."""
        found = [
            *self.rested.get(req, []),
            *(
                r
                for child in children_of(self.graph, req)
                for r in self._rules_under(child)
            ),
        ]
        return list(dict.fromkeys(found))

    def _item_line(self, item: Item, depth: int = 0) -> str:
        """A numbered requirement's line: a feature's rule total and story count, a refined need's rule total and
        need count, anything else's rules and criteria."""
        graph, req, pad = self.graph, item.req, "  " * depth
        if req is None:
            return f"{pad}{item.number}. Rules that reach no requirement ({len(self.loose)})"
        if isinstance(req, Feature):
            rules = _count(len(self._rules_under(req)), "rule")
            stories = _count(len(stories_under(graph, req)), "story", "stories")
            return f"{pad}{item.number}. {req.summary} ({rules}, {stories})"
        if children_of(graph, req):
            rules = _count(len(self._rules_under(req)), "rule")
            needs = _count(len(needs_under(graph, req)), "need")
            return f"{pad}{item.number}. {text(req)} ({rules}, {needs})"
        rules = _count(len(self.rested.get(req, [])), "rule")
        criteria = _count(len(criteria_of(graph, req)), "criterion", "criteria")
        return f"{pad}{item.number}. {text(req)} ({rules}, {criteria})"

    def lines(self) -> list[str]:
        """The node's lines; only while it would not fit, its dependency lists fold, then the deepest levels of its
        requirement tree, each remaining line counting what lies beneath."""
        if self._lines is None:
            deepest = max((n.count(".") + 1 for n in self.numbers()), default=1)
            out = self._header_and_body(False, deepest)
            for levels in range(deepest, 0, -1):
                if _fits(out):
                    break
                out = self._header_and_body(True, levels)
            self._lines = out
        return self._lines

    def _head(self, deps: list, uses: list, folded: bool) -> list[str]:
        graph, area = self.graph, self.area
        cmd = runner_command()
        out = [f"## Area {graph.name_of[area]}: {area.summary}", *area.binding()]
        for label, modules, tail in (
            ("Depends on", deps, f"`{cmd} show <module>` lists them"),
            ("Used by", uses, f"`{cmd} chain <module>` lists them"),
        ):
            if modules:
                named = f"{label}: {', '.join(graph.name_of[m] for m in modules)}"
                counts = _folded(graph, label, modules, tail)
                out.append(counts if folded and len(counts) < len(named) else named)
        return out

    def _header_and_body(self, folded: bool, levels: int) -> list[str]:
        graph, area = self.graph, self.area
        name, cmd = graph.name_of[area], runner_command()
        deps = [resolve(m) for m in area.depends_on]
        uses = [
            m
            for m in graph.inn[area]
            if isinstance(m, Module) and area in [resolve(d) for d in m.depends_on]
        ]
        out: list[str] = []
        above_entries = []
        for whole in above(area):
            other = node_of(graph, whole)
            if other.rules or other.numbered():
                above_entries.append((whole, len(other.rules), other.numbered()))
        if above_entries:
            out += [
                "",
                f"### Above ({len(above_entries)}), open each with `{cmd} area <name>`",
            ]
            for whole, rules, reqs in above_entries:
                out.append(
                    f"- {graph.name_of[whole]} ({_count(rules, 'rule')}, {_count(reqs, 'requirement')})"
                )
        out += guide_directory(area)
        for cls, group in _by_class(self.actors):
            out += ["", f"### {cls} ({len(group)})"]
            out += [f"- {graph.name_of[o]}: {o.summary}" for o in group]
        numbered = self.numbered()
        out += [
            "",
            f"### Requirements ({numbered}), open each with `{cmd} area {name} <n>`",
        ]
        if not self.items:
            out.append("No requirement is bound to this module.")

        def emit(items: list[Item], depth: int) -> None:
            for item in items:
                out.append(self._item_line(item, depth))
                if depth + 1 < levels:
                    emit(item.children, depth + 1)

        emit(self.items, 0)
        for cls, group in _by_class(self.counted):
            out += [
                "",
                f"### {cls} ({len(group)}), open each with `{cmd} area {name} {cls}`",
            ]
        parts = [m for m in graph.modules if m.parent is area]
        if parts:
            out += ["", f"### Parts ({len(parts)}), open each with `{cmd} area <name>`"]
            for part in parts:
                held = [
                    o
                    for o in graph.objs
                    if not isinstance(o, Module) and part in graph.touching(o)
                ]
                out.append(
                    f"- {graph.name_of[part]}: {part.summary} "
                    f"({_count(len(_rules(held)), 'rule')}, {sum(isinstance(o, Debt) for o in held)} debts)"
                )
        return self._head(deps, uses, folded) + out

    def child(self, number: str, folded: bool = False) -> list[str]:
        """Numbered requirement `number`, opened; `folded` prints its rules one line each instead of full entries."""
        key = (number, folded)
        if key not in self._children_text:
            self._children_text[key] = self._child_body(number, folded)
        return self._children_text[key]

    def _find(self, number: str) -> Item:
        def walk(items):
            for item in items:
                if item.number == number:
                    return item
                if (found := walk(item.children)) is not None:
                    return found
            return None

        found = walk(self.items)
        if found is None:
            opened = ", ".join(self.numbers()) or "none"
            raise SystemExit(
                f"no requirement {number}: {self.graph.name_of[self.area]} opens {opened}"
            )
        return found

    def _child_body(self, number: str, folded: bool) -> list[str]:
        graph, area = self.graph, self.area
        item = self._find(number)
        req = item.req
        if req is None:
            return rule_lines(
                graph, self.loose, "## Rules that reach no requirement", folded
            )
        rules = self.rested.get(req, [])
        out = [f"## {graph.name_of[req]}: {text(req)}"]
        children = children_of(graph, req)
        if isinstance(req, Feature) or children:
            out += [
                *req.prose(),
                *(f"Excludes: {e}" for e in getattr(req, "excludes", ())),
            ]
            kind = "Sub-features and stories" if isinstance(req, Feature) else "Needs"
            out += [
                "",
                f"### {kind} ({len(children)}), open each with "
                f"`{runner_command()} area {graph.name_of[area]} <n.m>`",
                *(
                    self._item_line(Item(child, f"{item.number}.{i}"))
                    for i, child in enumerate(children, 1)
                ),
            ]
        else:
            if isinstance(req, Story):
                out.append(f"So that: {req.so_that}")
            criteria = criteria_of(graph, req)
            out += ["", f"### Criteria ({len(criteria)})"]
            out += [f"- {c.summary} ({c.tag()})" for c in criteria]
        return out + ["", *rule_lines(graph, rules, "### Rules", folded)]


def node_of(graph: Graph, area: Module) -> Node:
    return scanned(("node", graph.name_of[area]), lambda: Node(graph, area))


def _class(name: str) -> type:
    cls = next((c for c in classes() if c.__name__ == name), None)
    if cls is None:
        raise SystemExit(f"no class {name}")
    return cls


def system_counts(graph: Graph) -> list[str]:
    members = graph.system_members()
    cmd = runner_command()
    return [
        f"## Area {NAMELESS}, open each with `{cmd} area system <Class>`",
        *[
            f"- {n} ({sum(type(o).__name__ == n for o in members)})"
            for n in sorted({type(o).__name__ for o in members})
        ],
    ]


def class_spec(graph: Graph, cls: type, area: Module | None = None):
    """(heading, entries, command) of the objects of a class in a module, or in the whole system when area is None."""
    cmd = runner_command()
    name = None if area is None else graph.name_of[area]
    objs = graph.system_members() if area is None else graph.members(area)
    where = "in the whole system" if name is None else f"in area {name}"
    target = f"system {cls.__name__}" if name is None else f"{name} {cls.__name__}"
    return (
        [f"## {cls.__name__} {where}"],
        [(graph.name_of[o], o.summary) for o in objs if isinstance(o, cls)],
        f"{cmd} area {target}",
    )


def child_lines(node: Node, number: str) -> list[str]:
    """Numbered requirement `number`, its rule entries folded to one line each when it would not fit the limit."""
    lines = node.child(number)
    return lines if _fits(lines) else node.child(number, True)


def module_guide_lines(
    graph: Graph, area: Module, number: int | None = None
) -> list[str]:
    return compose_module(area, node_of(graph, area).scenarios, number)


def area_lines(
    graph: Graph, name: str, arg: str | None = None, prefix: str = ""
) -> list[str]:
    """What `area <module|system>` prints: the module node, its guide, one of its numbered requirements, or the objects of a class."""
    if name == "system":
        if arg is None:
            return system_counts(graph)
        return tree_node(*class_spec(graph, _class(arg)), prefix)[0]
    area = graph.find(name)
    if not isinstance(area, Module):
        raise SystemExit(f"not a module: {name}")
    if arg is None:
        return node_of(graph, area).lines()
    is_guide, sec_num = guide_arg(arg, prefix)
    if is_guide:
        return module_guide_lines(graph, area, sec_num)
    if NUMBER.match(arg):
        return child_lines(node_of(graph, area), arg)
    return tree_node(*class_spec(graph, _class(arg), area), prefix)[0]


def _where_head(graph: Graph, path: str, part: Module, folded: bool) -> list[str]:
    """The path's line and how it is used; `folded` keeps only the first and last file of a long chain."""
    within = " < ".join(graph.name_of[m] for m in above(part))
    used = graph.used_because(path, folded)
    line = f"{path} belongs to {graph.name_of[part]}" + (
        f", part of {within}" if within else ""
    )
    return [line, *([used] if used else [])]


def _owner(graph: Graph, path: str) -> Module:
    part = graph.owner(path)
    if part is None:
        raise SystemExit(f"no module owns {path}")
    return part


def _chain_lines(graph: Graph, part: Module) -> list[str]:
    """One line per module of the file's chain: its counts and the command that opens its node, then where requirements
    are read, because a file's edit bounds are its module and the rules that name it."""
    cmd = runner_command()
    modules = [part, *above(part)]
    out = [f"## Modules ({len(modules)}), open each with `{cmd} area <name>`"]
    for module in modules:
        node = node_of(graph, module)
        out.append(
            f"- {graph.name_of[module]}: {module.summary} "
            f"({_count(len(node.rules), 'rule')}, {_count(node.numbered(), 'requirement')})"
        )
    out.append(
        f"Requirements are read at design time with `{cmd} requirements <topic>` and `{cmd} area <name>`."
    )
    return out


def where_parts(graph: Graph, path: str, folded: bool = False):
    """The owning module, its node, the rules of it or a whole above naming the file, and the header lines."""
    part = _owner(graph, path)
    node = node_of(graph, part)
    file = path.rsplit("/", 1)[-1]
    candidates = list(node.rules)
    for whole in above(part):
        for rule in node_of(graph, whole).rules:
            if rule not in candidates:
                candidates.append(rule)
    matched = [
        r for r in candidates if any(path in s or file in s for s in node.strings(r))
    ]
    return node, matched, _where_head(graph, path, part, folded)


def where_lines(graph: Graph, path: str, arg: str | None = None) -> list[str]:
    """What `where <path>` prints: the path lines, one line per module of the chain with its counts, and the rules
    naming the file; folding takes the rules to one line each, then the `used` chain, while it would not fit.
    """
    node, matched, head = where_parts(graph, path)
    if arg is not None and NUMBER.match(arg):
        return child_lines(node, arg)
    if arg is not None:
        return rules_lines(graph, path, matched, True, arg)
    short_head = _where_head(graph, path, _owner(graph, path), True)
    chain = _chain_lines(graph, node.area)

    def printed(used: list[str], fold_rules: bool) -> list[str]:
        out = [*used, *chain]
        if matched:
            out += ["", *rules_lines(graph, path, matched, fold_rules)]
        return out

    out: list[str] = []
    for used, fold_rules in ((head, False), (head, True), (short_head, True)):
        out = printed(used, fold_rules)
        if _fits(out):
            return out
    return out
