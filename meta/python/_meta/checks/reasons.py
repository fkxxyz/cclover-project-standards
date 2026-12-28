"""Reasons: missing, ungrounded and over-carried ones."""

from ..core.model import REFINE, RESTS_ON, KnowledgeObject, many, resolve
from ..core.runtime import Project, runner_command
from ..graph import Graph
from ..schema.architecture import Constraint, Concept, Debt, Decision, Strategy
from ..schema.documents import Document, Guide, Page, Section
from ..schema.governance import Placement, Rule, Standard
from ..schema.requirements import (
    Criterion,
    Feature,
    Goal,
    Problem,
    Quality,
    Story,
)

# what a reason may not name: any rule could fit a goal, feature, story or problem
BROAD = (Goal, Feature, Story, Problem)
# the documents whose reasons name the need they are for, not a rule kept true
DOCUMENTS = (Document, Guide, Page, Section)
# what says in `why` how the requirement it names would fail without it
SAID_WHY = (Constraint, Strategy, Concept, Decision, Standard, Placement, Rule)


def reason_structure(
    graph: Graph, project: Project
) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """What the reasons of the objects say about each other: (failures, warnings).

    An object that names a need refined into parts has not said which part it rests on, and fails. A reason named by more
    objects than the project allows is warned, because it is probably several dimensions that no dependent has told apart.
    Two reasons of one object, one resting on the other, are not redundant: they may say what it serves and what it builds on.
    """
    cited = {
        obj: {
            t
            for f, r, t in graph.edges[obj]
            if r is RESTS_ON and obj.reasoned and f == obj.reasoned
        }
        for obj in graph.objs
    }
    parts: dict = {}
    for obj in graph.objs:
        for _, relation, t in graph.edges[obj]:
            if relation is REFINE:
                parts.setdefault(t, []).append(obj)

    def within(need) -> set:
        return {p for part in parts.get(need, []) for p in {part} | within(part)}

    def label(obj) -> str:
        return graph.name_of[obj]

    carried: dict = {}
    for obj, targets in cited.items():
        for t in targets:
            carried.setdefault(t, []).append(obj)
    failed: list[tuple[str, str]] = []
    warned: list[tuple[str, str]] = []
    for target, dependents in carried.items():
        for dep in dependents:
            if target in parts:
                named = cited[dep] & within(target)
                failed.append(
                    (
                        label(dep),
                        (
                            f"names {label(target)} and its part {label(sorted(named, key=label)[0])}: drop {label(target)}"
                            if named
                            else f"names {label(target)}, which is refined into {', '.join(label(p) for p in parts[target])}: name the part it rests on"
                        ),
                    )
                )
        if project.reason_limit is not None and len(dependents) > project.reason_limit:
            kinds: dict = {}
            for dep in dependents:
                kinds[type(dep).__name__] = kinds.get(type(dep).__name__, 0) + 1
            mix = ", ".join(
                f"{n} {k}" for k, n in sorted(kinds.items(), key=lambda kv: -kv[1])[:4]
            )
            warned.append(
                (
                    label(target),
                    f"{len(dependents)} objects name it as their reason ({mix}), more than the {project.reason_limit} a reason may carry, so it is probably several dimensions: "
                    + (
                        "refine it into one quality for each, and move each dependent to the one it rests on"
                        if isinstance(target, (Goal, Quality))
                        else "give each dependent the reason it really rests on"
                    ),
                )
            )
    return failed, warned


def _specific_reason(graph: Graph, obj) -> list[str]:
    """What a reason names that any rule could fit: a goal, feature, story or problem, or a quality with no measurable
    target. A strategy may name the goal it approaches."""
    field = type(obj).reasoned
    cmd = runner_command()
    tail = (
        f"name the criterion or measurable quality it keeps true (`{cmd} list Criterion`, `{cmd} list Quality`), "
        "or add one and have the user confirm it, or delete the rule"
    )
    found = []
    for f, _, target in graph.edges[obj]:
        if f != field:
            continue
        if isinstance(target, BROAD) and not (
            isinstance(obj, Strategy) and isinstance(target, Goal)
        ):
            found.append(
                f"`{field}` names {graph.name_of[target]}, a {type(target).__name__}: {tail}"
            )
        elif isinstance(target, Quality) and not target.target:
            found.append(
                f"`{field}` names {graph.name_of[target]}, a Quality with no measurable target: {tail}"
            )
    return found


def _says_why(obj) -> list[str]:
    """A rule or choice says how the requirement it names would fail without it; a rule of the meta-code carries its own."""
    if not isinstance(obj, SAID_WHY):
        return []
    if isinstance(obj, Rule) and vars(type(obj)).get("own_need") is not None:
        return []  # the built-in rules carry the quality they protect
    if obj.why.strip():
        return []
    return ["says no why: say how the requirement it names would fail without it"]


def own_reason(graph: Graph, obj) -> list[tuple[str, str]]:
    """Whether one object's reason holds: a grounded one leads to a confirmed requirement, any other names an object,
    the reason names the criterion or measurable quality it keeps true, and a rule or choice says its `why`.
    """
    if not obj.reasoned:
        return []
    name = graph.name_of[obj]
    found = []
    if not isinstance(obj, DOCUMENTS):
        found += [(name, p) for p in _specific_reason(graph, obj)]
    found += [(name, p) for p in _says_why(obj)]
    if not obj.grounded:
        given = [resolve(b) for b in many(getattr(obj, obj.reasoned))]
        if not any(isinstance(v, KnowledgeObject) for v in given):
            found.append(
                (
                    name,
                    f"gives no reason: `{obj.reasoned}` references no requirement, fact or other object",
                )
            )
        return found
    reached = _needs_reached(graph, obj)
    if any(not need.provisional for need in reached):
        return found
    if reached:
        names = ", ".join(sorted(graph.name_of[need] for need in reached))
        found.append(
            (
                name,
                f"`{obj.reasoned}` reaches only unconfirmed requirements ({names}): ask the user to confirm them",
            )
        )
        return found
    found.append(
        (
            name,
            f"`{obj.reasoned}` reaches no confirmed feature, story, criterion or quality: name the one it serves, the project's own or a built-in `control.*` quality (`list Quality`), and ask the user only for product behaviour none of them covers",
        )
    )
    return found


def _needs_reached(graph: Graph, obj) -> set:
    """The requirements that chains of reason fields, and no other relation, lead to from an object."""
    needs, seen, queue = set(), {obj}, [obj]
    while queue:
        current = queue.pop()
        for field, _, target in graph.edges[current]:
            if field != current.reasoned or target in seen:
                continue
            seen.add(target)
            if isinstance(target, (Feature, Story, Criterion, Quality)):
                needs.add(target)
            else:
                queue.append(target)
    return needs


def shared_reasons(graph: Graph) -> list[tuple[str, str]]:
    """Hand-written prose is a standing exception: a document fails until a Decision that only it rests on says why.
    One whose prose is still to leave is
    warned as such instead."""
    reasons = {
        o: [resolve(b) for b in many(o.because)]
        for o in graph.objs
        if isinstance(o, Document)
    }
    failed = []
    for doc, given in reasons.items():
        if doc.unmigrated or any(isinstance(g, Debt) for g in given):
            continue
        decisions = [g for g in given if isinstance(g, Decision)]
        shared = [
            d
            for d in decisions
            if any(d in other for o, other in reasons.items() if o is not doc)
        ]
        if decisions and len(shared) == len(decisions):
            names = ", ".join(graph.name_of.get(d, "?") for d in shared)
            failed.append(
                (
                    graph.name_of[doc],
                    f"{doc.path}: hand-written prose whose reason ({names}) is shared with another document, so it excuses neither: give it a Decision only it rests on, or turn it into objects",
                )
            )
    return failed
