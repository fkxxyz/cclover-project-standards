"""The wording: each string is one sentence, and no two guides share a name."""

import dataclasses

from ..core.model import KnowledgeObject, sentence_problem
from ..graph import Graph
from ..schema.documents import Guide, guide_name


def _sentences(value, field: str):
    """Every string in a field, with the path that names it, skipping the objects it references."""
    if isinstance(value, str):
        yield field, value
    elif isinstance(value, (list, tuple)):
        for i, item in enumerate(value):
            yield from _sentences(item, f"{field}[{i}]")
    elif dataclasses.is_dataclass(value) and not isinstance(
        value, (type, KnowledgeObject)
    ):
        for f in dataclasses.fields(value):
            yield from _sentences(getattr(value, f.name), f"{field}.{f.name}")


def writing_problems(obj) -> list[str]:
    """Every string of an object that is not one sentence short enough to hold."""
    found = []
    values = [(f.name, getattr(obj, f.name)) for f in dataclasses.fields(obj)]
    values.append(("class_reason", type(obj).class_reason))
    for name, value in values:
        for field, text in _sentences(value, name):
            problem = sentence_problem(text)
            if problem:
                found.append(f"{field}: {problem}")
    return found


def shared_guide_names(graph: Graph) -> list[tuple[str, str]]:
    """A guide is asked for, and cited, by the last part of its name, so no two may share it."""
    names: dict = {}
    for guide in (o for o in graph.objs if isinstance(o, Guide)):
        names.setdefault(guide_name(guide), []).append(graph.name_of[guide])
    return [
        (full[0], f"shares the guide name {short} with {', '.join(full[1:])}")
        for short, full in names.items()
        if len(full) > 1
    ]
