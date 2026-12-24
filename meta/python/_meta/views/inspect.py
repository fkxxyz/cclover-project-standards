"""One object in full, and every class, element and relation in effect."""

import dataclasses

from ..core.element import Element, show_item
from ..core.model import KnowledgeObject, classes, relations_of, resolve
from ..graph import Graph
from ..schema.joins import JOINS, class_names


def show(graph: Graph, obj: KnowledgeObject) -> list[str]:
    cls = type(obj)
    chapter = f", arc42 {', '.join(map(str, cls.chapter))}" if cls.chapter else ""
    out = [f"## {graph.name_of[obj]} ({cls.__name__}{chapter})", obj.summary]
    if obj.tag():
        out.append(f"tag: {obj.tag()}")
    if "carried_reason" in vars(cls):
        out.append(f"carried reason: {vars(cls)['carried_reason']}")
    for f in dataclasses.fields(obj):
        if f.name == "summary":
            continue
        val = getattr(obj, f.name)
        if isinstance(val, (tuple, list)):
            if not val:
                continue
            out.append(f"{f.name}:")
            for item in val:
                out.append(f"  - {show_item(graph.name_of, item)}")
        elif isinstance(val, dict):
            if not val:
                continue
            out.append(f"{f.name}:")
            for k in sorted(val):
                out.append(f"  - {k}: {show_item(graph.name_of, val[k])}")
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


def describe_types() -> str:
    out = []
    for cls in sorted(classes(), key=lambda c: c.__name__):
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
        fields = parameters(cls)
        chapter = f" [arc42 {', '.join(map(str, cls.chapter))}]" if cls.chapter else ""
        out += [
            f"{cls.__name__}{chapter}{' (' + ', '.join(flags) + ')' if flags else ''}",
            f"  {cls.question}",
            f"  parameters: {fields}  (? = optional)",
        ] + relation_line(cls)
    for cls in classes(Element):  # values inside a field, not objects
        out += [
            f"{cls.__name__} (element)",
            f"  {' '.join((cls.__doc__ or '').split())}",
            f"  parameters: {parameters(cls)}  (? = optional)",
        ] + relation_line(cls)
    for relation, pairs in JOINS.items():
        out += [f"{relation.value} (relation)"] + [
            f"  {class_names(s)} -> {class_names(t)}" for s, t in pairs
        ]
    return "\n".join(out)
