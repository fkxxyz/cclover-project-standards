from .._meta import ROOT, Actor, Node, Scenario, Strategy
from ..requirements import facts, features, users
from . import decisions, modules


class Party(Actor):
    """What crosses the boundary, checked by the file it crosses through; who it is, is the user it names."""

    via: str
    user: "users.User | None" = None

    def check(self):
        return [] if (ROOT / self.via).exists() else [f"path does not exist: {self.via}"]


agent = Party(
    summary="Loads SKILL.md and prints the guides it routes to.", via="SKILL.md", user=users.agent, uses=(modules.router, modules.guides)
)
copying_project = Party(summary="A project that holds a copy of the meta-code and its own knowledge package.", via="meta/update", uses=(modules.meta,))
reader = Party(summary="Reads README.md, the entry of the repository's GitHub page.", via="README.md", user=users.reader, uses=(modules.front_page,))

routed_guidance = Strategy(
    summary="A short router loaded in every session sends the agent to one guide at the moment it is needed, so a session pays only for what its task reaches.",
    because=(features.always_loaded, facts.context_cost),
)

checked_knowledge = Strategy(
    summary="Knowledge is objects checked by the language and by the gate, read through commands, and rendered only for a framework or a person.",
    because=(decisions.language_objects, decisions.files_for_readers_without_commands),
)

session = Scenario(
    summary="An agent loads SKILL.md, runs the project's briefing, then prints each guide the routing table names as its task reaches that moment.",
    involves=(modules.router, modules.guides),
)

meta_update = Scenario(
    summary="A change to the meta-code is made here with a fixture, then copied into projects by meta/update, which runs their check.",
    involves=(modules.meta,),
)

linked_directory = Node(
    summary="Not deployed: this directory is linked into an agent's skills directory and read in place, so its working tree is live.",
    runs=(modules.router, modules.guides),
)
