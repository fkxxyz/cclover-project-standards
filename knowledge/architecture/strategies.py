from .._meta import Strategy
from ..requirements import facts
from ..requirements.features import governance
from . import decisions

routed_guidance = Strategy(
    summary="A short router loaded in every session sends the agent to one guide at the moment it is needed, so a session pays only for what its task reaches.",
    because=(governance.loaded_first, facts.context_cost),
    why="A session that reads one short router reaches the one guide its moment needs instead of the whole method.",
)

checked_knowledge = Strategy(
    summary="Knowledge is objects checked by the language and by the gate, read through commands, and rendered only for a framework or a person.",
    because=(decisions.language_objects, decisions.files_for_readers_without_commands),
    why="Knowledge the code can contradict fails the gate when it is checked against the code rather than trusted as prose.",
)
