"""The claims: the requirement tree is whole, what is required is delivered and verified, and tests exist."""

from ..core.model import tests_of
from ..core.runtime import NODE_LIMIT
from ..graph import Graph
from ..schema.architecture import Constraint, Module, Topic, above
from ..schema.requirements import (
    Criterion,
    Feature,
    Goal,
    Quality,
    Story,
    check_tests,
)
from ..views.queries import listed_requirements, whole_requirements_lines


def requirement_problems(graph: Graph) -> list[tuple[str, str]]:
    """The requirement layer's tree is whole; that its references point down only is checked by JOINS."""
    found = []
    for obj in graph.objs:
        name = graph.name_of[obj]
        if isinstance(obj, Story) and not any(
            isinstance(o, Criterion) and o.of is obj for o in graph.inn[obj]
        ):
            found.append((name, "has no criterion: say how one observes it is met"))
        if isinstance(obj, Criterion) and not obj.tests and not obj.manual:
            found.append((name, "no test or manual check verifies it: name one"))
        if isinstance(obj, Criterion) and obj.of is None and not obj.provisional:
            found.append(
                (
                    name,
                    "belongs to no story; only a provisional criterion may wait for one",
                )
            )
        if isinstance(obj, Feature) and obj.parent is None and not obj.serves:
            found.append((name, "is a top-level feature serving no goal"))
    return found + topic_problems(graph)


def topic_problems(graph: Graph) -> list[tuple[str, str]]:
    """When the whole list exceeds one node, every listed constraint, quality and feature is held by a topic."""
    if len("\n".join(whole_requirements_lines(graph))) <= NODE_LIMIT:
        return []
    held = {
        target
        for topic in graph.objs
        if isinstance(topic, Topic)
        for field, _, target in graph.edges[topic]
        if field == "holds"
    }
    return [
        (
            graph.name_of[obj],
            "no topic holds it: name it in the holds of a topic so a change finds it",
        )
        for obj in listed_requirements(graph)
        if isinstance(obj, (Constraint, Quality, Feature)) and obj not in held
    ]


def undelivered(graph: Graph) -> list[tuple[str, str]]:
    """Every requirement is delivered: every module answers for a confirmed one, itself, through its whole or through a
    part, the project says who uses it, and no feature, story, quality or goal is left without what delivers it.
    """

    def held(obj, field: str) -> list:
        return [t for f, _, t in graph.edges[obj] if f == field]

    def of(cls) -> list:
        return [o for o in graph.objs if isinstance(o, cls)]

    modules, features, stories = of(Module), of(Feature), of(Story)
    qualities = of(Quality)
    met = {t for m in modules for t in held(m, "satisfies")}

    def answers(m) -> bool:
        return any(
            isinstance(t, (Feature, Story, Quality)) and not t.provisional
            for t in held(m, "satisfies")
        )

    def delivered(quality) -> bool:
        seen, queue = {quality}, [quality]
        while queue:
            need = queue.pop()
            if need in met:
                return True
            for q in qualities:
                if q not in seen and need in held(q, "refines"):
                    seen.add(q)
                    queue.append(q)
        return False

    found = [
        (
            graph.name_of[m],
            "satisfies no confirmed requirement: name in `satisfies` the feature, story or quality it, its whole or one of its parts is responsible for, a built-in `control.*` quality included, and ask the user only for product behaviour none of them covers",
        )
        for m in modules
        if not any(map(answers, [*above(m), *graph.within(m)]))
    ]
    if all(s.provisional for s in stories):
        found.append(
            (
                "structure",
                "no confirmed story: ask the user who uses the project and what they want to get done, as only they confirm a requirement",
            )
        )
    parts = {t for f in features for t in held(f, "parent")}
    told = {t for s in stories for t in held(s, "of")}
    found += [
        (graph.name_of[f], "has no story: say who wants what from it")
        for f in features
        if f not in parts and f not in told
    ]
    found += [
        (
            graph.name_of[s],
            "no module satisfies it: name it in the `satisfies` of the module that delivers it",
        )
        for s in stories
        if s not in met
    ]
    found += [
        (
            graph.name_of[s],
            "no guide serves it: an agent remembers nothing, so name it in the `serves` of the guide that takes a fresh one through it",
        )
        for s in stories
        if held(s, "agent") and not graph.guides_of(s)
    ]
    found += [
        (graph.name_of[q], "no module satisfies it or a quality that refines it")
        for q in qualities
        if not q.is_carried() and not delivered(q)  # the skill delivers what it carries
    ]
    reached = {t for f in features for t in held(f, "serves")}
    reached |= {t for q in qualities for t in held(q, "refines")}
    found += [
        (graph.name_of[g], "no feature serves it and no quality refines it")
        for g in of(Goal)
        if g not in reached
    ]
    return found


def claim_problems(graph: Graph, obj) -> list[tuple[str, str]]:
    """The test paths an object names exist; a Criterion checks its own, more strictly."""
    if isinstance(obj, Criterion):
        return []
    return [(graph.name_of[obj], p) for p in check_tests(tests_of(obj))]
