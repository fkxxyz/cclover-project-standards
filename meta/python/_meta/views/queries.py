"""The requirements tree, the governance view and the chain of what rests on an object."""

from collections import deque

from ..core.model import many
from ..core.runtime import Project
from ..graph import Graph
from ..schema.documents import Document, Generated
from ..schema.governance import GovernanceKind, Placement, Rule, Standard
from ..schema.requirements import Criterion, Feature, Situation, Story
from .areas import object_line


def requirement_tree(graph: Graph, situation=None) -> list[str]:
    """Features, their stories and the stories' criteria, each criterion tagged with how it is verified. Given a
    situation, only the stories that happen in it."""
    if situation is not None and not isinstance(situation, Situation):
        raise SystemExit(f"not a situation: {graph.name_of[situation]}")

    def kids(cls, attr, owner):
        return [
            o for o in graph.objs if isinstance(o, cls) and getattr(o, attr) is owner
        ]

    def story(s, indent):
        users = [u for u in many(s.user) if u is not None]
        agents = [a for a in many(s.agent) if a is not None]
        if users and agents:
            who = f"{', '.join(graph.name_of[u] for u in users)} or {', '.join(graph.name_of[a] for a in agents)}"
        elif agents:
            acts = list(
                dict.fromkeys(
                    u for a in agents for u in many(a.acts_for) if u is not None
                )
            )
            who = f"{', '.join(graph.name_of[a] for a in agents)} for {', '.join(graph.name_of[u] for u in acts)}"
        else:
            who = ", ".join(graph.name_of[u] for u in users)
        where = f"; in {graph.name_of[s.situation]}" if s.situation else ""
        lines = [f"{indent}- {graph.name_of[s]}: {s.summary} (as {who}{where})"]
        return lines + [
            f"{indent}  {object_line(graph, c)}" for c in kids(Criterion, "of", s)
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
        lines = [f"{indent}{object_line(graph, f)}"]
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
        out += ["", "## Criteria in no story"] + [object_line(graph, c) for c in loose]
    return out


def governance_view(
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
        if isinstance(o, Rule) and (kind is None or o.governance_kind() is kind)
    ]
    managed = [
        o for o in graph.objs if isinstance(o, (Generated, Document)) and kind is None
    ]
    if standards:
        out += ["", "## Standard"]
        for o in standards:
            out.append(object_line(graph, o))
            out.append(f"  {o.rule}")
    if placements:
        out += ["", "## Placement"]
        for o in placements:
            out.append(object_line(graph, o))
            if o.rule:
                out.append(f"  {o.rule}")
    if rules:
        out += ["", "## Rule"]
        for o in rules:
            out.append(object_line(graph, o))
    if managed:
        out += ["", "## Managed files"]
        for o in managed:
            out.append(f"- {graph.name_of[o]} [{o.path}]: {o.summary}")
    if len(out) == 1:
        out.append("(none)")
    return out


def chain_tree(graph: Graph, start, depth: int) -> list[str]:
    """What rests on `start`, as a tree: each object once, under the first object that reaches it, with the field that holds the reference."""
    out = [object_line(graph, start).removeprefix("- ")]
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


def class_listing(graph: Graph, cls: type) -> list[str]:
    return [f"## {cls.__name__}"] + [
        object_line(graph, o) for o in graph.objs if isinstance(o, cls)
    ]


def dependents_list(graph: Graph, start) -> list[str]:
    """Everything resting on `start`, directly or not, each with its distance."""
    seen, queue = {start}, deque([(start, 0)])
    out = [f"## Dependents of {graph.name_of[start]}"]
    while queue:
        obj, distance = queue.popleft()
        for dep in sorted(graph.inn[obj], key=graph.name_of.__getitem__):
            if dep not in seen:
                seen.add(dep)
                queue.append((dep, distance + 1))
                out.append(f"{distance + 1} {object_line(graph, dep)}")
    return out
