from .._meta import ROOT, APPLIES_TO, Actor, Node, Scenario
from ..requirements import users
from ..requirements.features import governance, knowledge_system
from . import modules


class Party(Actor):
    """What crosses the boundary, checked by the file it crosses through; who it is, is the user it names."""

    relations = {"user": APPLIES_TO, "agent": APPLIES_TO}
    via: str
    user: "users.User | None" = None
    agent: "users.Agent | None" = None

    def check(self):
        return (
            [] if (ROOT / self.via).exists() else [f"path does not exist: {self.via}"]
        )


agent = Party(
    summary="Loads SKILL.md and prints the guides it routes to.",
    via="SKILL.md",
    agent=users.agent,
    uses=(modules.router, modules.guides),
)
copying_project = Party(
    summary="A project that holds a copy of the meta-code and its own knowledge package.",
    via="meta/update",
    uses=(modules.meta,),
)
reader = Party(
    summary="Reads README.md, the entry of the repository's GitHub page.",
    via="README.md",
    user=users.user,
    uses=(modules.front_page,),
)


session = Scenario(
    summary="An agent loads SKILL.md, runs the project's briefing, then prints each guide the routing table names as its task reaches that moment.",
    involves=(modules.router, modules.guides),
    serves=(governance.always_loaded, knowledge_system.one_command),
)

meta_update = Scenario(
    summary="A meta-code change updates requirements, decisions, and a `meta/fixtures/` case here, verifies with `meta/test <fixture>[/<case>]`, and copies to projects via `meta/update <project>...`.",
    involves=(modules.meta,),
    serves=(knowledge_system.own_language,),
)

linked_directory = Node(
    summary="Not deployed: this directory is linked into an agent's skills directory and read in place, so its working tree is live.",
    runs=(modules.router, modules.guides),
)
