"""What the project as a whole lacks or exceeds: documents, the reading rule, chapters and pillars."""

from ..core.files import glob_match, project_files
from ..core.runtime import ROOT
from ..graph import Graph
from ..rules.coverage import (
    DOCUMENT_GLOB,
    unguarded_documents,
    unguarded_large_modules,
    unguarded_paths,
    unused_code,
)
from ..schema.documents import BRIEFING_RULE, module_sources, sections_of
from ..schema.governance import GovernanceKind


def completeness(graph: Graph) -> list[tuple[str, str]]:
    """What the project as a whole still lacks or exceeds."""
    return (
        _unregistered_documents()
        + _unowned_paths()
        + _reading_rule()
        + _empty_entries(graph)
        + _unused_code()
        + _large_modules()
        + _empty_module_guides(graph)
        + _empty_chapters(graph)
        + _empty_pillars(graph)
    )


def _unregistered_documents() -> list[tuple[str, str]]:
    loose = unguarded_documents()
    if not loose:
        return []
    noun = "file matches" if len(loose) == 1 else "files match"
    return [
        (
            "structure",
            f"{len(loose)} {noun} {DOCUMENT_GLOB} and no Document or Generated names them, first: {', '.join(loose[:3])}",
        )
    ]


def _unowned_paths() -> list[tuple[str, str]]:
    return [("structure", f"no module owns {top}") for top in unguarded_paths()]


def _empty_entries(graph: Graph) -> list[tuple[str, str]]:
    return [
        (graph.name_of[m], f"`entries` glob matches no file: {g}")
        for m in graph.modules
        for g in m.entries
        if not any(glob_match(p, g) for p in project_files())
    ]


def _unused_code() -> list[tuple[str, str]]:
    return [
        (
            path,
            "nothing uses it: delete it, or declare what loads it with a Command, a test reference or `Module.entries`",
        )
        for path in unused_code()
    ]


def _large_modules() -> list[tuple[str, str]]:
    return unguarded_large_modules()


def _empty_module_guides(graph: Graph) -> list[tuple[str, str]]:
    return [
        (
            graph.name_of[m],
            "module guide cites no code: add a `Source` pointing to a file or directory this module owns",
        )
        for m in graph.modules
        if sections_of(m) and not module_sources(m)
    ]


def _reading_rule() -> list[tuple[str, str]]:
    entry = ROOT / "AGENTS.md"
    if not entry.is_file() or BRIEFING_RULE in " ".join(
        entry.read_text("utf-8").split()
    ):
        return []
    return [
        (
            "structure",
            f"AGENTS.md lacks the reading rule for the briefing command: import `BRIEFING_RULE` from the meta-code and render it beside the command ({BRIEFING_RULE})",
        )
    ]


def _empty_chapters(graph: Graph) -> list[tuple[str, str]]:
    # what the meta-code carries is every project's alike, so it answers no chapter for one of them
    answered = {c for o in graph.objs if not o.is_carried() for c in o.chapter}
    return [
        ("structure", f"arc42 chapter {n} has no object")
        for n in range(1, 13)
        if n not in answered
    ]


def _empty_pillars(graph: Graph) -> list[tuple[str, str]]:
    covered = {o.governance_kind() for o in graph.objs}
    return [
        ("structure", f"governance kind {k.value} has no object")
        for k in GovernanceKind
        if k not in covered
    ]
