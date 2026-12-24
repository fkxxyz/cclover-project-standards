"""What belongs to a module: `area`, `where` and the warning over its budget."""

from ..core.model import estimate_tokens
from ..graph import Graph
from ..schema.architecture import Actor, Module, above

NAMELESS = "(whole system)"


def object_line(graph, obj):
    tag = f" [{obj.tag()}]" if obj.tag() else ""
    return f"- {graph.name_of[obj]}{tag}: {obj.summary}"


def area_view(graph: Graph, area: Module):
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
            ["", f"### Parts ({len(parts)})"] + [object_line(graph, m) for m in parts]
            if parts
            else []
        )
    )
    return graph.members(area), heading


def group_by_class(graph, objs, heading, binding=False, weigh=None):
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
            out.append(object_line(graph, obj))
            if binding and not isinstance(obj, Module):
                out += ["  " + line for d in obj.binding() for line in d.splitlines()]
            if weigh is not None:
                size = sum(len(line.encode()) + 1 for line in out[first:])
                weigh[graph.name_of[obj]] = (name, size)
    return out


def where_for(graph: Graph, part: Module) -> tuple[str, dict, str]:
    members, heading = area_view(graph, part)
    up = above(part)
    members = list(members) + [  # what the wholes it is part of follow binds it too
        o
        for m in up
        for o in graph.out[m] + graph.inn[m]
        if not isinstance(o, Module) and type(o).cascades and o not in members
    ]
    within = " < ".join(graph.name_of[m] for m in up)
    weighed: dict = {}
    printed = "\n".join(
        group_by_class(
            graph, list(dict.fromkeys(members)), heading, binding=True, weigh=weighed
        )
    )
    return printed, weighed, within


def area_listing(graph: Graph, name: str) -> list[str]:
    """What `area` prints for a module's name, or for `system`."""
    if name == "system":
        return group_by_class(graph, graph.system_members(), f"## Area {NAMELESS}")
    area = graph.find(name)
    if not isinstance(area, Module):
        raise SystemExit(f"not a module: {name}")
    members, heading = area_view(graph, area)
    return group_by_class(graph, members, heading)


def where_report(graph: Graph, path: str, budget: int | None) -> list[str]:
    """What `where` prints for a project-relative path."""
    part = graph.owner(path)
    if part is None:
        raise SystemExit(f"no module owns {path}")
    body, weighed, within = where_for(graph, part)
    printed = (
        f"{path} belongs to {graph.name_of[part]}"
        + (f", part of {within}" if within else "")
        + "".join(f"\n{line}" for line in [graph.used_because(path)] if line)
        + f"\n{body}"
    )
    return [printed] + over_budget(printed, weighed, budget)


def over_budget(printed: str, weighed: dict, budget: int | None) -> list[str]:
    """The warning that ends a `where` over its budget: what it weighs, where the weight is, and what to do."""
    tokens = estimate_tokens(printed)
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
