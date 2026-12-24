from .._meta import GovernanceKind, Placement, Standard
from .. import requirements
from ..architecture.goals import sell

commit_rule = Standard(
    summary="Commits",
    rule="A commit message is one line in English.",
    because=(lambda: requirements.one_line, lambda: requirements.order),
    kind=GovernanceKind.WORKFLOW,
)
knowledge_rule = Standard(
    summary="Knowledge objects",
    rule="Update knowledge objects before editing code.",
    because=(lambda: requirements.searches_miss, lambda: requirements.order),
    kind=GovernanceKind.KNOWLEDGE,
)
src_layout = Placement(summary="Application source modules", path="src", because=(sell, lambda: requirements.order))
