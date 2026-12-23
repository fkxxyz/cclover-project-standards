"""Reasons: missing, unknown and over-carried ones."""

from ..core.elements import Unknown
from ..core.model import REFINE, RESTS_ON, KnowledgeObject, many, resolve
from ..core.runtime import Project
from ..graph import Graph
from ..schema.architecture import Debt, Decision
from ..schema.documents import Document
from ..schema.requirements import Goal, Quality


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


def own_reason(
    graph: Graph, obj
) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """Whether one object gives a reason: (failures, warnings)."""
    if not obj.reasoned:
        return [], []
    name = graph.name_of[obj]
    given = [resolve(b) for b in many(getattr(obj, obj.reasoned))]
    unknowns = (
        [v for v in given if isinstance(v, Unknown)]
        if obj.reasoned == "because"
        else []
    )
    warned = [
        (name, f"reason unknown: {u.note}" if u.note else "reason unknown")
        for u in unknowns
    ]
    if (
        type(obj).class_reason
        or unknowns
        or any(isinstance(v, KnowledgeObject) for v in given)
    ):
        return [], warned
    return [
        (
            name,
            f"gives no reason: `{obj.reasoned}` references no requirement, fact or other object, and its class gives none",
        )
    ], warned


def shared_reasons(graph: Graph) -> list[tuple[str, str]]:
    """Hand-written prose is a standing exception: a document warns until a Decision that only it rests on says why.
    One whose prose is still to leave is warned as such instead."""
    reasons = {
        o: [resolve(b) for b in many(o.because)]
        for o in graph.objs
        if isinstance(o, Document)
    }
    warned = []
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
            warned.append(
                (
                    graph.name_of[doc],
                    f"{doc.path}: hand-written prose whose reason ({names}) is shared with another document, so it excuses neither: give it a Decision only it rests on, or turn it into objects",
                )
            )
    return warned
