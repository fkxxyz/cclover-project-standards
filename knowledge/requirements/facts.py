"""Observations about the world that the architecture and the guides rest on, each with the reason it holds."""

from .._meta import Fact

modules_differ = Fact(
    summary="An architecture module need not match any language's module, as a project mixing Python, TypeScript and C++ shows."
)
postponed = Fact(
    summary="An agent fixes what fails the gate and postpones indefinitely what it is allowed to leave.",
    text=("Leaving it costs the task in hand nothing, while fixing it costs the task time, and no later session remembers it was left.",),
)
context_cost = Fact(
    summary="Every sentence loaded into a session is paid by every session that loads it, and what bloats the context buries what matters.",
    text=("A model's attention is spread over everything loaded, so text that matters to few tasks dilutes what matters to this one.",),
)
knowledge_is_understanding = Fact(
    summary="An agent knows a project only through its knowledge, so when the knowledge loses control the agent does too.",
    text=("It starts each session with no memory, and the code shows what is done but not why or what must keep holding.",),
)
