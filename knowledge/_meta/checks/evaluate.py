"""Runs every check, each object's own under a time limit."""

import queue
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
        calls = _Calls(limit)
        for obj in graph.objs:
            failed, noted = _object_problems(graph, project, obj, calls)
            found += failed
            warned += noted
        calls.close()
        found += cycles(graph) + completeness(graph, project, size)
        warned += where_budget_warnings(graph, project)
        return found, sorted(warned)


def _object_problems(
    graph: Graph, project: Project, obj, calls: "_Calls"
) -> tuple[list[tuple[str, str]], list[tuple[str, str]]]:
    name = graph.name_of[obj]
    found = [(name, p) for p in writing_problems(obj)]
    found += [(name, p) for p in calls.of(obj, "check")[0]]
    warned = []
    items, raised = calls.of(obj, "warn")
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


class _Calls:
    """Calls objects' methods, each within `limit` seconds. Under a limit they share one thread, because a thread per call
    costs more than most checks do; a call that overruns keeps its thread, and the next call gets a new one.
    """

    def __init__(self, limit):
        self.limit = limit
        self.queues: tuple[queue.SimpleQueue, queue.SimpleQueue] | None = None

    def of(self, obj, method: str) -> tuple[list[str], bool]:
        """(what `obj.method()` returns, False), or (what went wrong, True)."""

        def call():
            try:
                return list(getattr(obj, method)()), False
            except Exception as exc:
                return [f"{method} raised {type(exc).__name__}: {exc}"], True

        if self.limit is None:
            return call()
        if self.queues is None:
            self.queues = queue.SimpleQueue(), queue.SimpleQueue()
            threading.Thread(target=_serve, args=self.queues, daemon=True).start()
        tasks, results = self.queues
        tasks.put(call)
        try:
            return results.get(timeout=self.limit)
        except queue.Empty:
            self.close()
            return [f"{method} exceeded {self.limit:g} s"], True

    def close(self) -> None:
        """Lets the thread end once it is done with what it holds."""
        if self.queues is not None:
            self.queues[0].put(None)
            self.queues = None


def _serve(tasks: queue.SimpleQueue, results: queue.SimpleQueue) -> None:
    while (call := tasks.get()) is not None:
        results.put(call())
