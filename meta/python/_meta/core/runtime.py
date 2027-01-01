"""The one home of ambient state: where the project is, its settings, and the state of this run."""

import contextlib
import dataclasses
from pathlib import Path
from typing import Any, Protocol

ROOT = (
    Path(__file__).resolve().parents[3]
)  # the project's root: the directory holding the knowledge package
META = __name__.rsplit(".", 2)[0]  # the meta-code's own package
PACKAGE = META.rsplit(".", 1)[0]  # the knowledge package holding it
NODE_LIMIT = 6000  # characters one agent-facing node may print; not configurable, a node over it fails the check
DESIGN_FAULT = (
    "This is no simple error but a design fault, a refactoring signal: solve it by redesigning from its purpose; "
    "trimming, folding, splitting or exempting to pass it is no fix; tell the user first when that reaches beyond your task."
)  # the one sentence every finding of something over a size limit carries


class Overrun(str):
    """The failure of a check cut off at its time limit: what it would have found is unknown."""


@dataclasses.dataclass(frozen=True)
class Project:
    name: str
    check_timeout: float = (
        3  # seconds the briefing gives each check(); `check` gives them no limit
    )
    reason_limit: int | None = (
        20  # objects that may name one object as their reason before it warns; None: never
    )
    command: str = (
        f"python -m {PACKAGE}"  # command printed in the briefing and render diagnostics
    )


class LoadedGraph(Protocol):
    """What the layers up to the graph's need of it; `graph.Graph` implements it."""

    objs: list
    modules: list
    name_of: dict

    def owner(self, path: str) -> Any:
        """The module that claims a project-relative path most specifically, or None."""
        ...

    def within(self, area: Any) -> set:
        """The module and every part below it, at any depth."""
        ...

    def unused(self) -> list[str]:
        """The code files no entry reaches."""
        ...


class _Run:
    graph: LoadedGraph | None = None
    project: Project | None = None
    cache: dict | None = None  # scans shared within one evaluation
    created: list = []  # every knowledge object, in the order it was created


_run = _Run()

COMMANDS: dict = (
    {}
)  # the knowledge system's own commands by name, each (usage, does, arity, function)


def created() -> list:
    return _run.created


def current_graph() -> LoadedGraph:
    if _run.graph is None:
        raise RuntimeError("no graph is active: load the package first")
    return _run.graph


def activate(graph: LoadedGraph, project: Project) -> None:
    """Sets the graph and the project that the objects of this run see."""
    _run.graph, _run.project = graph, project


def objects() -> list:
    """Every object of the package being run, for a Rule's check."""
    return list(current_graph().objs)


def runner_command() -> str:
    return _run.project.command if _run.project else f"python -m {PACKAGE}"


@contextlib.contextmanager
def evaluating(graph: LoadedGraph, project: Project):
    """One evaluation of the project: its graph and settings apply and each scan of the files is made once."""
    previous = _run.graph, _run.project, _run.cache
    _run.graph, _run.project, _run.cache = graph, project, {}
    try:
        yield
    finally:
        _run.graph, _run.project, _run.cache = previous


@contextlib.contextmanager
def caching():
    """Scans made inside are made once: by the evaluation under way, or else for this block alone."""
    previous = _run.cache
    _run.cache = {} if previous is None else previous
    try:
        yield
    finally:
        _run.cache = previous


def scanned(key, scan):
    """`scan()`, computed once per evaluation under `key`."""
    if _run.cache is None:
        return scan()
    if key not in _run.cache:
        _run.cache[key] = scan()
    return _run.cache[key]
