from .._meta import GovernanceKind, Placement, Standard
from .. import requirements

commit_rule = Standard(
    summary="Commits",
    rule="A commit message is one line in English.",
    because=(lambda: requirements.one_line, lambda: requirements.ordered),
    why="A commit message of several sentences buries what the commit changed, and the history is read one line per commit.",
    kind=GovernanceKind.WORKFLOW,
)
knowledge_rule = Standard(
    summary="Knowledge objects",
    rule="Update knowledge objects before editing code.",
    because=(lambda: requirements.searches_miss, lambda: requirements.ordered),
    why="Knowledge that states what the code no longer does is still believed, so a change edits the objects before the code.",
    kind=GovernanceKind.KNOWLEDGE,
)
src_layout = Placement(
    summary="Application source modules",
    path="src",
    because=(lambda: requirements.ordered,),
    why="A module under no area folder is owned by nothing, so a session finds it only by searching.",
)
