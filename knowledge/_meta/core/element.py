"""The base of every element, and what reads any element: its kind in a section, its citation and how `show` prints it."""

from typing import Any, cast

from .model import Kind, KnowledgeObject, many, resolve

# An element is a value inside an object's field, not an object: it has no name of its own and is reached through
# the object holding it. Every string is one sentence; a field that needs several holds a tuple of them.


class Element:
    """Base of every element."""

    def shown(self, names: dict) -> str:
        """The element as `show` prints it, `names` giving each object's name."""
        return str(self)

    def said(self) -> tuple:
        """(field, value) of each value the element prints as a sentence."""
        return ()

    def run_kind(self) -> type:
        """What renders the element: only a kind with a `render_run` prints anything."""
        return type(self)

    def problems(self, field: str, inline: bool = False) -> list[str]:
        """Checks of this element's values against the project, beyond structural renderability."""
        return []


class _Sentences:
    @staticmethod
    def render_run(run, whole):
        return [" ".join(run)]


def run_kind(item):
    """The kind that renders an item of a section."""
    if isinstance(item, str):
        return _Sentences
    return (
        item.run_kind() if isinstance(item, (Element, KnowledgeObject)) else type(item)
    )


def cite_all(see, whole) -> str:
    """The parenthetical citation of what `see` holds."""
    if see is None:
        return ""
    cites = [
        cast(Any, target).cite(whole) for target in map(resolve, many(resolve(see)))
    ]
    return f" ({'; '.join(cites)})"


def show_item(names: dict, raw) -> str:
    """One value of a field as `show` prints it."""
    v = resolve(raw)
    if isinstance(v, KnowledgeObject):
        return v.reference(names)
    if isinstance(v, Element):
        return v.shown(names)
    if isinstance(v, (tuple, list)):
        return ": ".join(show_item(names, part) for part in v)
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, Kind):
        return v.name
    return str(v)


def unsayable(field: str, value) -> list[str]:
    """Why a value cannot be printed as a sentence, if it cannot."""
    v = resolve(value)
    if isinstance(v, (str, KnowledgeObject)):
        return []
    return [
        f"{field}: holds {_held(v)}, which prints as no sentence: write a string or name an object"
    ]


def item_problems(field: str, raw) -> list[str]:
    """Why a section cannot print an item, or what the item cites."""
    item = resolve(raw)
    if not hasattr(run_kind(item), "render_run"):
        return [
            f"{field}: holds {_held(item)}, which renders nothing: a section holds sentences, elements that print, commands, guides and documents"
        ]
    if isinstance(item, str):
        return []
    found = [
        p
        for name, value in cast(Element, item).said()
        for p in unsayable(f"{field}.{name}", value)
    ]
    try:
        see = resolve(getattr(item, "see", None))
        targets = [] if see is None else [resolve(t) for t in many(see)]
    except Exception:
        targets = []  # the graph reports a reference that does not resolve
    for target in targets:
        if not (isinstance(target, KnowledgeObject) or hasattr(target, "cite")):
            found.append(
                f"{field}.see: holds {_held(target)}, which cannot be cited: name an object"
            )
    return found


def item_value_problems(field: str, raw) -> list[str]:
    """Checks of an element item and any cited elements against the project."""
    item = resolve(raw)
    if isinstance(item, str):
        return []
    found = item.problems(field) if isinstance(item, Element) else []
    try:
        see = resolve(getattr(item, "see", None))
        targets = [] if see is None else [resolve(t) for t in many(see)]
    except Exception:
        targets = []
    for target in targets:
        if isinstance(target, Element):
            found += target.problems(f"{field}.see", inline=True)
    return found


def _held(value) -> str:
    if isinstance(value, (tuple, list)):
        return "a nested sequence"
    return (
        type(value).__name__
        if isinstance(value, (Element, KnowledgeObject))
        else "a plain value"
    )


def reason_label(names: dict, reason) -> str:
    value = resolve(reason)
    if isinstance(value, KnowledgeObject) and value in names:
        return names[value]
    return str(value)


def more_lines(item, indent) -> list[str]:
    return [f"{indent}- {m}" for m in item.more]
