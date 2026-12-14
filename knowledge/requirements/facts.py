"""Observations about the world that the architecture and the guides rest on, stated by the director."""

from .._meta import Fact

modules_differ = Fact(
    summary="An architecture module need not match any language's module, as a project mixing Python, TypeScript and C++ shows."
)
postponed = Fact(summary="An agent fixes what fails the gate and postpones indefinitely what it is allowed to leave.")
context_cost = Fact(
    summary="Every sentence loaded into a session is paid by every session that loads it, and what bloats the context buries what matters."
)
