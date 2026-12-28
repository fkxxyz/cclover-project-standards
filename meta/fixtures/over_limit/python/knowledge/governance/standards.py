from .._meta import GovernanceKind, Placement, Standard, control
from .. import requirements

commit_rule = Standard(
    summary="Commits",
    rule="A commit message is one line in English.",
    because=(lambda: requirements.one_line, lambda: requirements.tidy),
    why="A commit message of several sentences buries what the commit changed, and the history is read one line per commit.",
    kind=GovernanceKind.WORKFLOW,
)
knowledge_rule = Standard(
    summary="Knowledge objects",
    rule="Update knowledge objects before editing code.",
    because=(lambda: requirements.unnamed_unread, control.knowledge_true),
    why="Knowledge that states what the code no longer does is still believed, so a change edits the objects before the code.",
    kind=GovernanceKind.KNOWLEDGE,
)
src_layout = Placement(
    summary="Application source modules",
    path="src",
    rule="Place each module under its area folder in src/.",
    because=(control.found_directly,),
    why="A module under no area folder is owned by nothing, so a session finds it only by searching.",
)
