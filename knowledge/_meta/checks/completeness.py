"""What the project as a whole lacks or exceeds: documents, the reading rule, chapters, pillars and budgets."""

from ..core.files import glob_match
from ..core.model import KnowledgeObject, estimate_tokens, many, resolve
from ..core.runtime import ROOT, Project
from ..graph import Graph
from ..rules.coverage import EveryFileIsDocument
from ..schema.architecture import Module
from ..schema.documents import BRIEFING_RULE, Document, unregistered
from ..schema.governance import GovernanceKind
from ..views.areas import where_for


def completeness(graph: Graph, project: Project, size: int) -> list[tuple[str, str]]:
    """What the project as a whole still lacks or exceeds."""
    return (
        _unregistered_documents(graph)
        + _reading_rule()
        + _empty_chapters(graph)
        + _empty_pillars(graph)
        + _over_first_layer(project, size)
        + _replaced_methods(graph)
    )


def _unregistered_documents(graph: Graph) -> list[tuple[str, str]]:
    doc_rules = [o for o in graph.objs if isinstance(o, EveryFileIsDocument)]
    loose = [
        p
        for p in unregistered(("**/*.md",))
        if not any(any(glob_match(p, g) for g in many(r.glob)) for r in doc_rules)
    ]
    if not loose:
        return []
    noun = "file matches" if len(loose) == 1 else "files match"
    return [
        (
            "structure",
            f"{len(loose)} {noun} **/*.md and no Document or Generated names them, first: {', '.join(loose[:3])}",
        )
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
    answered = {c for o in graph.objs for c in o.chapter}
    covered = {c for o in graph.objs if isinstance(o, Document) for c in o.unmigrated}
    return [
        ("structure", f"arc42 chapter {n} has no object")
        for n in range(1, 13)
        if n not in answered and n not in covered
    ]


def _empty_pillars(graph: Graph) -> list[tuple[str, str]]:
    covered = {o.governance_kind() for o in graph.objs}
    return [
        ("structure", f"governance kind {k.value} has no object")
        for k in GovernanceKind
        if k not in covered
    ]


def _over_first_layer(project: Project, size: int) -> list[tuple[str, str]]:
    if size <= project.budget:
        return []
    return [
        (
            "structure",
            f"first layer is {size} tokens, over the budget of {project.budget}",
        )
    ]


def _replaced_methods(graph: Graph) -> list[tuple[str, str]]:
    names = sorted(
        {
            c.__name__
            for obj in graph.objs
            for c in type(obj).__mro__
            if c is not KnowledgeObject
            and issubclass(c, KnowledgeObject)
            and "detail" in vars(c)
            and callable(vars(c)["detail"])
        }
    )
    return [
        (
            "structure",
            f"{name} defines `detail()`, which is replaced by `binding()` for `where` and `show <name>` for full fields",
        )
        for name in names
    ]


def where_budget_warnings(graph: Graph, project: Project) -> list[tuple[str, str]]:
    """Modules whose `where` prints more than the project's budget."""
    if project.where_budget is None:
        return []
    parents = {
        resolve(m.parent)
        for m in graph.objs
        if isinstance(m, Module) and m.parent is not None
    }
    over = []
    for m in graph.objs:
        if isinstance(m, Module) and m not in parents:
            printed, _, _ = where_for(graph, m)
            tokens = estimate_tokens(printed)
            if tokens > project.where_budget:
                over.append((tokens, graph.name_of[m]))
    if not over:
        return []
    over.sort(key=lambda item: (-item[0], item[1]))
    worst_tokens, worst_name = over[0]
    noun = "module" if len(over) == 1 else "modules"
    return [
        (
            "structure",
            f"{len(over)} {noun} over the where budget of {project.where_budget:,}, worst: {worst_name} ({worst_tokens:,})",
        )
    ]
