from .._meta import Placement
from ..architecture import decisions, strategies
from ..requirements.features import engineering, governance, knowledge_system

requirements = Placement(
    summary="Product requirements, user roles, situations, criteria and facts",
    path="knowledge/requirements",
    rule="Keep requirements and facts here with no imports from architecture or governance.",
    because=(knowledge_system.downward,),
    why="A requirement that could import the architecture above it would rest on how the product is built instead of on what is needed.",
)
architecture = Placement(
    summary="Software architecture objects: modules, actors, strategies, decisions, constraints, debts and terms",
    path="knowledge/architecture",
    rule="Keep one file per architectural kind, importing only requirements and peer architecture.",
    because=(decisions.three_pillar_governance,),
    why="Architecture objects rest on requirements and never on repository governance, so the two pillars stay apart.",
)
governance_pkg = Placement(
    summary="Repository governance objects: session standards, file placements, automated rules and AGENTS.md",
    path="knowledge/governance",
    rule="Place repository rules, placements, standards and entry generators here rather than under architecture.",
    because=(decisions.three_pillar_governance,),
    why="Repository norms kept under architecture would be invisible to the completeness check and buried in the whole system.",
)
guides = Placement(
    summary="Task-moment guides printed on demand by command",
    path="knowledge/guides",
    rule="Keep one file per task moment and register every guide in the routing tables.",
    because=(strategies.routed_guidance, decisions.files_for_readers_without_commands),
    why="A guide the routing table does not name is reached by no session, because an agent reads only what its task's row points to.",
)
meta_impl = Placement(
    summary="Meta-code implementations (`meta/python`, `meta/typescript`) and meta scripts (`meta/test`, `meta/update`)",
    path="meta",
    rule="Edit the canonical meta-code under `meta/`, in the layer that owns the behaviour, and copy `meta/python/_meta/` to `knowledge/_meta/`.",
    because=(decisions.plain_overwrite, knowledge_system.updated),
    why="A meta-code edit that stays in one project leaves the other projects copying the old behaviour.",
)
fixtures = Placement(
    summary="Dual-language fixture packages and expected outputs defining meta-code behaviour",
    path="meta/fixtures",
    rule="Every meta-code feature starts with a fixture under `meta/fixtures/` referenced by a verifiable claim.",
    because=(decisions.fixtures_define, engineering.admitted),
    why="A behaviour no fixture pins can change in one language while the other keeps the old output.",
)
git_hooks = Placement(
    summary="Versioned Git hooks activated via `core.hooksPath`",
    path=".githooks",
    rule="Keep repository-owned commit hooks here rather than in local `.git/hooks`.",
    because=(governance.own_check, engineering.smallest),
    why="A hook that runs the fast gate catches a red check before the commit leaves, without any session having to remember it.",
)
