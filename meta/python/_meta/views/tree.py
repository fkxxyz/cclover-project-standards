"""The one way every flat set of named objects is printed: a one-line listing that groups by name segments when it would not fit a node."""

from ..core.runtime import NODE_LIMIT


def _under(entries, prefix: str) -> list[tuple[str, str]]:
    return sorted(
        (
            (name, text)
            for name, text in entries
            if not prefix or name == prefix or name.startswith(prefix + ".")
        ),
        key=lambda entry: entry[0],
    )


def _base(names: list[str]) -> str:
    """The leading name segments every entry's parent shares: the lines are written relative to it."""
    common: list[str] = []
    for segments in zip(*(name.split(".")[:-1] for name in names)):
        if len(set(segments)) != 1:
            break
        common.append(segments[0])
    return ".".join(common)


def _relative(name: str, base: str) -> str:
    return name[len(base) + 1 :] if base and name.startswith(base + ".") else name


def _join(base: str, segment: str) -> str:
    return f"{base}.{segment}" if base else segment


def short_names(graph, objs) -> dict:
    """The shortest dotted suffix of each object's name that no other object in `objs` shares."""
    names = {o: graph.name_of[o] for o in objs}
    out = {}
    for obj in objs:
        parts = names[obj].split(".")
        for k in range(1, len(parts) + 1):
            candidate = ".".join(parts[-k:])
            if not any(
                other is not obj
                and (
                    names[other] == candidate or names[other].endswith("." + candidate)
                )
                for other in objs
            ):
                out[obj] = candidate
                break
        else:
            out[obj] = names[obj]
    return out


def accepted_name(graph, obj) -> str:
    """The shortest dotted suffix of an object's name that `find` accepts for it, or its full name."""
    parts = graph.name_of[obj].split(".")
    for k in range(1, len(parts) + 1):
        candidate = ".".join(parts[-k:])
        hits = graph.matches(candidate)
        if len(hits) == 1 and hits[0] is obj:
            return candidate
    return graph.name_of[obj]


def node(
    heading: list[str], entries, command: str, prefix: str = ""
) -> tuple[list[str], list[str]]:
    """(printed lines, the prefixes it groups into) for the names under prefix.

    One line each: `- <name relative to the base the names share>: <text>`, the base printed after the heading. When the
    lines would not fit NODE_LIMIT, the heading states the command once and each deeper group becomes one line with its
    count. A group that cannot be split is printed whole, so the check fails on it.
    """
    items = _under(entries, prefix)
    base = _base([name for name, _ in items])
    head = [heading[0] + (f" (names under {base})" if base else ""), *heading[1:]]
    if not items:
        return [*head, "(none)"], []
    lines = [(_relative(name, base), text) for name, text in items]
    whole = [*head, *(f"- {rel}: {text}" for rel, text in lines)]
    groups = sorted({rel.split(".", 1)[0] for rel, _ in lines if "." in rel})
    if len("\n".join(whole)) <= NODE_LIMIT or not groups:
        return whole, []
    prefix = f"{base}." if base else ""
    grouped_head = [
        heading[0]
        + (f" (names under {base})" if base else "")
        + f", open each with `{command} {prefix}<group>`",
        *heading[1:],
    ]
    leaves = [f"- {rel}: {text}" for rel, text in lines if "." not in rel]
    opens = [
        f"- {segment} ({sum(rel.split('.', 1)[0] == segment for rel, _ in lines)})"
        for segment in groups
    ]
    return [*grouped_head, *leaves, *opens], [
        _join(base, segment) for segment in groups
    ]


def listing(heading: list[str], entries, command: str, prefix: str = "") -> list[str]:
    """The printed lines of `node`."""
    return node(heading, entries, command, prefix)[0]
