"""The shape of the graph: names, module dependencies, cycles, joins and unattached objects."""

from ..graph import Graph
from ..schema.architecture import Module, above
from ..schema.joins import JOINS, class_names
from ..schema.requirements import Premise


def naming_problems(graph: Graph) -> list[tuple[str, str]]:
    """What loading found: names that are missing or doubled, and references that do not resolve."""
    return list(graph.naming)


def dependency_problems(graph: Graph) -> list[tuple[str, str]]:
    """What a module may depend on: a module that is not its whole or its part, and a dependency between parts
    is also declared by the parts that contain them, one level below their nearest common whole.
    """
    found = []
    for mod in (o for o in graph.objs if isinstance(o, Module)):
        name, up = graph.name_of[mod], above(mod)
        for dep in mod.depends_on:
            if not isinstance(dep, Module):
                continue  # what `use` may join is checked by JOINS
            theirs = [dep] + above(dep)
            if dep is mod or dep in up or mod in theirs:
                found.append(
                    (
                        name,
                        f"depends on {graph.name_of[dep]}, which contains it or is contained by it",
                    )
                )
                continue
            common = next((x for x in up if x in theirs), None)
            if common is None:
                continue  # different wholes: nothing above them to agree with
            mine = ([mod] + up)[: ([mod] + up).index(common)]
            wide = theirs[: theirs.index(common)]
            lifted, target = mine[-1], wide[-1]
            if (
                lifted is not mod or target is not dep
            ) and target not in lifted.depends_on:
                found.append(
                    (
                        name,
                        f"depends on {graph.name_of[dep]}, so {graph.name_of[lifted]} must depend on "
                        f"{graph.name_of[target]}: a dependency between parts shows one level up",
                    )
                )
    return found


def join_problems(graph: "Graph") -> list[tuple[str, str]]:
    found = []
    for obj in graph.objs:
        for field, relation, target in graph.edges[obj]:
            if relation is None:
                continue
            pairs = JOINS[relation]
            if any(isinstance(obj, s) and isinstance(target, t) for s, t in pairs):
                continue
            allowed = [class_names(t) for s, t in pairs if isinstance(obj, s)]
            found.append(
                (
                    graph.name_of[obj],
                    f"{field}: holds {graph.name_of[target]}, a {type(target).__name__}, which `{relation.value}` from a {type(obj).__name__} "
                    + (
                        f"cannot reach; it reaches only {'; '.join(allowed)}"
                        if allowed
                        else "cannot reach, since it starts from no such class"
                    ),
                )
            )
    return found


def unattached(graph: Graph) -> list[tuple[str, str]]:
    """An object that no chain of relations other than traces joins to a module, to the file a module owns, or to a
    system-wide object dangles: nothing in the architecture would notice it go stale. Requirements and facts have their
    own rules, and a chain does not pass through them, or every object resting on a goal would be joined.
    """

    def placed(o) -> bool:
        return isinstance(o, Module) or o.anywhere or o in graph.home

    found = []
    for obj in graph.objs:
        if isinstance(obj, Premise) or placed(obj):
            continue
        seen, queue = {obj}, [obj]
        while queue and not any(placed(o) for o in seen):
            for o in graph.near[queue.pop()] - seen:
                if not isinstance(o, Premise):
                    seen.add(o)
                    queue.append(o)
        if not any(placed(o) for o in seen):
            found.append(
                (
                    graph.name_of[obj],
                    "belongs to no module: no relation but a trace joins it, even through other objects, to a module or a system-wide object",
                )
            )
    return found


def cycles(graph: Graph) -> list[tuple[str, str]]:
    state: dict = {}
    stack: list = []
    found: dict = {}

    def visit(obj):
        state[obj] = 1
        stack.append(obj)
        for ref in graph.out[obj]:
            if ref.acyclic and state.get(ref) == 1:
                loop = stack[stack.index(ref) :]
                found[frozenset(loop)] = loop + [ref]
            elif ref.acyclic and ref not in state:
                visit(ref)
        stack.pop()
        state[obj] = 2

    for obj in graph.objs:
        if obj.acyclic and obj not in state:
            visit(obj)
    return [
        (
            graph.name_of[loop[0]],
            "cycle: " + " -> ".join(graph.name_of[o] for o in loop),
        )
        for loop in found.values()
    ]
