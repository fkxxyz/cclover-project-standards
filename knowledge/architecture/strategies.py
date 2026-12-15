from .._meta import Strategy
from ..requirements import facts
from ..requirements.features import governance
from . import decisions

routed_guidance = Strategy(
    summary="A short router loaded in every session sends the agent to one guide at the moment it is needed, so a session pays only for what its task reaches.",
    because=(governance.always_loaded, facts.context_cost),
)

checked_knowledge = Strategy(
    summary="Knowledge is objects checked by the language and by the gate, read through commands, and rendered only for a framework or a person.",
    because=(decisions.language_objects, decisions.files_for_readers_without_commands),
)
