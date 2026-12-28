"""One object in full, and every class, element and relation in effect."""

import dataclasses

from ..core.element import Element, show_item
from ..core.model import Kind, KnowledgeObject, Relation, classes, relations_of, resolve
from ..core.runtime import NODE_LIMIT, runner_command
from ..graph import Graph
from ..schema.joins import JOINS, class_names
from .needs import served, text

RELATIONS = "relations"  # the group the fixed relations are listed under, beside the files that define the classes


def _kind(obj) -> Kind | None:
    """The kind an object declares: its own `kind` field, or the one its class names in `class_kind`."""
    kind = getattr(obj, "kind", None)
    if not isinstance(kind, Kind):
        kind = getattr(type(obj), "class_kind", None)
    return kind if isinstance(kind, Kind) else None


def _listed(val) -> bool:
    """Whether a field's value prints as a list of items, which a node over the limit folds to one line."""
    return isinstance(val, (tuple, list, dict)) and bool(val)


def _items(graph: Graph, val) -> list[str]:
    """A list field's items, one line each."""
    if isinstance(val, dict):
        return [f"{k}: {show_item(graph.name_of, val[k])}" for k in sorted(val)]
    return [show_item(graph.name_of, item) for item in val]


def _object(graph: Graph, obj: KnowledgeObject, folded=()) -> list[str]:
    """The object's heading, fields and dependents; a list field named in `folded` prints as one line with its count."""
    cls = type(obj)
    name = graph.name_of[obj]
    out = [f"## {name} ({cls.__name__})", obj.summary]
    kind = _kind(obj)
    if kind is not None:
        out.append(f"kind: {kind.value}")
    if obj.tag() and (kind is None or obj.tag() != kind.name):
        out.append(f"tag: {obj.tag()}")
    for f in dataclasses.fields(obj):
        if f.name == "summary" or (f.name == "kind" and kind is not None):
            continue
        val = getattr(obj, f.name)
        if isinstance(val, (tuple, list, dict)):
            if not val:
                continue
            if f.name in folded:
                out.append(
                    f"{f.name} ({len(val)}), listed by `{runner_command()} show {name} {f.name}`"
                )
            else:
                out.append(f"{f.name}:")
                out += [f"  - {item}" for item in _items(graph, val)]
        else:
            v = resolve(val)
            if v is None or v == "" or v is False:
                continue
            out.append(f"{f.name}: {show_item(graph.name_of, v)}")
    deps = sorted(graph.inn[obj], key=graph.name_of.__getitem__)
    if deps:
        more = f", +{len(deps) - 10} more" if len(deps) > 10 else ""
        out.append(
            f"referenced by ({len(deps)}): {', '.join(graph.name_of[d] for d in deps[:10])}{more}"
        )
    return out


def _printed_objects(value, found: set | None = None) -> set:
    """The objects whose sentence the printed value already shows: direct fields, never an element's targets."""
    found = set() if found is None else found
    value = resolve(value)
    if isinstance(value, KnowledgeObject):
        found.add(value)
    elif isinstance(value, (tuple, list)):
        for item in value:
            _printed_objects(item, found)
    return found


def _serves(graph: Graph, obj: KnowledgeObject, printed: set) -> list[str]:
    """The requirements the object serves that its fields did not print, one line each under the command opening them."""
    reqs = [req for req in served(graph, obj) if req not in printed]
    if not reqs:
        return []
    return [
        "",
        f"### Serves ({len(reqs)}), open each with `{runner_command()} show <name>`",
        *[f"- {graph.name_of[req]}: {text(req)}" for req in reqs],
    ]


def _show_lines(graph: Graph, obj: KnowledgeObject, folded=()) -> list[str]:
    printed = set()
    for f in dataclasses.fields(obj):
        if f.name != "summary":
            _printed_objects(getattr(obj, f.name), printed)
    return [*_object(graph, obj, folded), *_serves(graph, obj, printed)]


def _long_fields(graph: Graph, obj: KnowledgeObject) -> list[str]:
    """The object's list fields, the longest printed first, which a node over the limit folds in that order."""
    sized = []
    for f in dataclasses.fields(obj):
        val = getattr(obj, f.name)
        if _listed(val):
            sized.append((len("\n".join(_items(graph, val))), f.name))
    return [name for _, name in sorted(sized, key=lambda pair: (-pair[0], pair[1]))]


def show_view(graph: Graph, obj: KnowledgeObject) -> tuple[list[str], list[str]]:
    """(lines, the list fields they fold) of `show <name>`: folds the longest fields while the node would not fit."""
    folded: list[str] = []
    lines = _show_lines(graph, obj, folded)
    if len("\n".join(lines)) <= NODE_LIMIT:
        return lines, folded
    for field in _long_fields(graph, obj):
        folded.append(field)
        lines = _show_lines(graph, obj, folded)
        if len("\n".join(lines)) <= NODE_LIMIT:
            break
    return lines, folded


def show(graph: Graph, obj: KnowledgeObject) -> list[str]:
    """The object in full, then one line for each requirement it serves that its fields did not already print."""
    return show_view(graph, obj)[0]


def show_field(graph: Graph, obj: KnowledgeObject, field: str) -> list[str]:
    """One list field of an object, one line per item, as `show <name> <field>` prints it."""
    name = graph.name_of[obj]
    for f in dataclasses.fields(obj):
        if f.name == field:
            val = getattr(obj, f.name)
            items = (
                _items(graph, val) if _listed(val) else [show_item(graph.name_of, val)]
            )
            return [
                f"## {name} {field} ({len(items)})",
                *(f"- {item}" for item in items),
            ]
    raise SystemExit(f"no field {field} in {name}")


def parameters(cls) -> str:
    return ", ".join(
        f.name
        + (
            ""
            if f.default is dataclasses.MISSING
            and f.default_factory is dataclasses.MISSING
            else "?"
        )
        for f in dataclasses.fields(cls)
    )


def relation_line(cls) -> list[str]:
    declared = relations_of(cls)
    return (
        [f"  relations: {', '.join(f'{k} ({r.value})' for k, r in declared.items())}"]
        if declared
        else []
    )


def _class_lines(cls) -> list[str]:
    flags = (
        ["full"] * cls.full
        + ["collect"] * cls.collect
        + ["acyclic"] * cls.acyclic
        + [f"reasoned by {cls.reasoned}"] * bool(cls.reasoned)
        + ["grounded"] * cls.grounded
        + ["anywhere"] * cls.anywhere
        + ["does not cascade"] * (not cls.cascades)
        + ["abstract"] * bool(cls.__abstractmethods__)
    )
    chapter = f" [arc42 {', '.join(map(str, cls.chapter))}]" if cls.chapter else ""
    return [
        f"{cls.__name__}{chapter}{' (' + ', '.join(flags) + ')' if flags else ''}",
        f"  {cls.question}",
        f"  parameters: {parameters(cls)}  (? = optional)",
    ] + relation_line(cls)


def _relation_named(name: str) -> Relation | None:
    return next((r for r in Relation if r.name.lower() == name), None)


def _group_of(cls) -> str:
    """The group a class belongs to: the file that defines it, named by the last part of its module."""
    return getattr(cls, "__module__", "").rsplit(".", 1)[-1] or "(unnamed)"


def type_groups() -> dict:
    """Every class and element grouped by the file that defines it, so a project splits a group by splitting its file."""
    groups: dict = {}
    for cls in sorted(classes(), key=lambda c: c.__name__):
        groups.setdefault(_group_of(cls), []).append(cls)
    for element in sorted(classes(Element), key=lambda c: c.__name__):
        groups.setdefault(_group_of(element), []).append(element)
    return groups


def _type_line(cls) -> str:
    """A class or element as a listing line: its name, its arc42 chapters, and the question it answers."""
    if issubclass(cls, Element):
        return f"- {cls.__name__}: {' '.join((cls.__doc__ or '').split())}"
    chapter = f" [arc42 {', '.join(map(str, cls.chapter))}]" if cls.chapter else ""
    return f"- {cls.__name__}{chapter}{': ' + cls.question if cls.question else ''}"


def _relation_line(relation: Relation) -> str:
    return f"- {relation.name.lower()} ({relation.value}): {len(JOINS.get(relation, ()))} pairs"


def _group_lines(groups: dict, name: str) -> list[str]:
    cmd = runner_command()
    if name == RELATIONS:
        return [
            f"## Relations ({len(list(Relation))}), open each with `{cmd} types <relation>`",
            *[_relation_line(r) for r in Relation],
        ]
    members = groups[name]
    return [
        f"## Types in {name} ({len(members)}), open each with `{cmd} types <Name>`",
        *[_type_line(c) for c in members],
    ]


def describe_types(name: str | None = None) -> str:
    """`types`: the classes and elements grouped by the file that defines them, and the relations; a group lists its
    classes with their questions, and a class, element or relation opens in full."""
    groups = type_groups()
    if name is not None:
        cls = next((c for c in classes() if c.__name__ == name), None)
        if cls is not None:
            return "\n".join(_class_lines(cls))
        element = next((c for c in classes(Element) if c.__name__ == name), None)
        if element is not None:
            return "\n".join(
                [
                    f"{element.__name__} (element)",
                    f"  {' '.join((element.__doc__ or '').split())}",
                    f"  parameters: {parameters(element)}  (? = optional)",
                ]
                + relation_line(element)
            )
        if name == RELATIONS or name in groups:
            return "\n".join(_group_lines(groups, name))
        relation = _relation_named(name)
        if relation is not None:
            return "\n".join(
                [f"{relation.name.lower()} ({relation.value}) (relation)"]
                + [
                    f"  {class_names(s)} -> {class_names(t)}"
                    for s, t in JOINS.get(relation, ())
                ]
            )
        raise SystemExit(f"no class, element, relation or group {name}")
    names = sorted([*groups, RELATIONS])
    out = [
        f"## Types ({len(names)} groups), open each with `{runner_command()} types <group>`"
    ]
    for group in names:
        if group == RELATIONS:
            listed = ", ".join(r.name.lower() for r in Relation)
            out.append(f"- {group} ({len(list(Relation))}): {listed}")
        else:
            listed = ", ".join(c.__name__ for c in groups[group])
            out.append(f"- {group} ({len(groups[group])}): {listed}")
    return "\n".join(out)
