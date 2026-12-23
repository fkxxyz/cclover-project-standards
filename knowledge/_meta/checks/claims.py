"""The claims: the requirement tree is whole, what is required is satisfied, and tests exist."""

from ..core.model import SATISFY
from ..graph import Graph
from ..schema.architecture import Module, Scenario
from ..schema.requirements import Criterion, Feature, Goal, Quality, Story, check_tests


def requirement_problems(graph: Graph) -> list[tuple[str, str]]:
    """The requirement layer's tree is whole; that its references point down only is checked by JOINS."""
    found = []
    for obj in graph.objs:
        name = graph.name_of[obj]
        if isinstance(obj, Story) and not any(
            isinstance(o, Criterion) and o.of is obj for o in graph.inn[obj]
        ):
            found.append((name, "has no criterion: say how one observes it is met"))
        if isinstance(obj, Criterion) and obj.of is None and not obj.provisional:
            found.append(
                (
                    name,
                    "belongs to no story; only a provisional criterion may wait for one",
                )
            )
        if isinstance(obj, Feature) and obj.parent is None and not obj.serves:
            found.append((name, "is a top-level feature serving no goal"))
    return found


def unsatisfied(graph: Graph) -> list[tuple[str, str]]:
    """Once a project has features, every area is responsible for one, every feature has a module responsible for it,
    its stories or its sub-features, and every scenario names the requirements it serves.
    """
    if not any(isinstance(o, Feature) for o in graph.objs):
        return []
    met = {t for o in graph.objs for _, r, t in graph.edges[o] if r is SATISFY}
    modules = [o for o in graph.objs if isinstance(o, Module)]

    def feature_met(f) -> bool:
        return f in met or any(
            (isinstance(o, Story) and o.of is f and o in met)
            or (isinstance(o, Feature) and o.parent is f and feature_met(o))
            for o in graph.inn[f]
        )

    found = [
        (
            graph.name_of[a],
            "satisfies nothing: name in `satisfies` the features or qualities it, or a part of it, is responsible for",
        )
        for a in modules
        if a.parent is None and not any(m.satisfies for m in graph.within(a))
    ]
    found += [
        (
            graph.name_of[f],
            "no module satisfies it, one of its stories, or a sub-feature",
        )
        for f in graph.objs
        if isinstance(f, Feature) and not feature_met(f)
    ]
    found += [
        (
            graph.name_of[s],
            "serves nothing: name in `serves` the stories, qualities or features this scenario exists for",
        )
        for s in graph.objs
        if isinstance(s, Scenario) and not s.serves
    ]
    return found


def claim_problems(graph: Graph, obj) -> list[tuple[str, str]]:
    """What one object claims to verify or serve: its test paths exist, and a scenario serves only requirements."""
    name = graph.name_of[obj]
    found = []
    if not isinstance(obj, Criterion) and getattr(obj, "tests", ()):
        found += [(name, p) for p in check_tests(obj.tests)]
    if isinstance(obj, Scenario):
        for field, _, target in graph.edges[obj]:
            if field == "serves" and not isinstance(
                target, (Goal, Feature, Story, Quality)
            ):
                found.append(
                    (
                        name,
                        f"serves {graph.name_of[target]}: a Scenario's `serves` names only a Goal, Feature, Story or Quality",
                    )
                )
    return found
