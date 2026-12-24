"""Runs every check, each object's own under a time limit."""

import threading

from ..core.runtime import Project, evaluating
from ..graph import Graph
from ..schema.architecture import HelpCommand, run_help_together
from .claims import claim_problems, requirement_problems, undelivered
from .commands import command_problems
from .completeness import completeness, where_budget_warnings
from .reasons import own_reason, reason_structure, shared_reasons
from .shape import (
    cycles,
    dependency_problems,
    join_problems,
    naming_problems,
    unattached,
)
from .writing import shared_guide_names, writing_problems


def evaluate(
    graph: Graph, project: Project, limit, size: int
) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    """(failures, sorted warnings) of the whole graph, giving each `check()` and `warn()` `limit` seconds."""
    with evaluating(graph, project):
        found = (
            naming_problems(graph)
            + dependency_problems(graph)
            + requirement_problems(graph)
            + shared_guide_names(graph)
            + join_problems(graph)
            + unattached(graph)
            + undelivered(graph)
        )
        reason_failed, warned = reason_structure(graph, project)
        found += reason_failed + shared_reasons(graph)
        run_help_together([o for o in graph.objs if isinstance(o, HelpCommand)], limit)
        for obj in graph.objs:
            failed, noted = _object_problems(graph, project, obj, limit)
            found += failed
            warned += noted
        found += cycles(graph) + completeness(graph, project, size)
        warned += where_budget_warnings(graph, project)
        return found, sorted(warned)


def _object_problems(
    graph: Graph, project: Project, obj, limit
) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    name = graph.name_of[obj]
    found = [(name, p) for p in writing_problems(obj)]
    found += [(name, p) for p in _call_within(obj, "check", limit)[0]]
    warned = []
    items, raised = _call_within(obj, "warn", limit)
    if raised:
        found += [(name, p) for p in items]
    else:
        warned += [(name, w) for w in items]
    found += claim_problems(graph, obj)
    found += own_reason(graph, obj)
    found += [(name, p) for p in command_problems(graph, project, obj)]
    if obj.collect and not graph.inn[obj]:
        found.append((name, "nothing references it, so it leaves (Git keeps it)"))
    return found, warned


def _call_within(obj, method: str, limit) -> tuple[list[str], bool]:

    def call():
        try:
            return list(getattr(obj, method)()), False
        except Exception as exc:
            return [f"{method} raised {type(exc).__name__}: {exc}"], True

    if limit is None:
        return call()
    result: list = []
    worker = threading.Thread(target=lambda: result.append(call()), daemon=True)
    worker.start()
    worker.join(limit)
    return result[0] if result else ([f"{method} exceeded {limit:g} s"], True)
