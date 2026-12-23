from .._meta import Placement
from ..architecture import decisions, strategies
from ..requirements.features import engineering, governance, knowledge_system

requirements = Placement(
    summary="Product requirements, user roles, situations, criteria and facts",
    path="knowledge/requirements",
    rule="Keep requirements and facts here with no imports from architecture or governance.",
    because=(knowledge_system.needs_below,),
)
architecture = Placement(
    summary="Software architecture objects: modules, actors, strategies, decisions, constraints, debts and terms",
    path="knowledge/architecture",
    rule="Keep one file per architectural kind, importing only requirements and peer architecture.",
    because=(decisions.three_pillar_governance,),
)
governance_pkg = Placement(
    summary="Repository governance objects: session standards, file placements, automated rules and AGENTS.md",
    path="knowledge/governance",
    rule="Place repository rules, placements, standards and entry generators here rather than under architecture.",
    because=(decisions.three_pillar_governance,),
)
guides = Placement(
    summary="Task-moment guides printed on demand by command",
    path="knowledge/guides",
    rule="Keep one file per task moment and register every guide in the routing tables.",
    because=(strategies.routed_guidance, decisions.files_for_readers_without_commands),
)
meta_impl = Placement(
    summary="Meta-code implementations (`meta/python`, `meta/typescript`) and meta scripts (`meta/test`, `meta/update`)",
    path="meta",
    rule="Edit the canonical meta-code under `meta/`, in the layer that owns the behaviour, and copy `meta/python/_meta/` to `knowledge/_meta/`.",
    because=(decisions.plain_overwrite, knowledge_system.own_language),
)
fixtures = Placement(
    summary="Dual-language fixture packages and expected outputs defining meta-code behaviour",
    path="meta/fixtures",
    rule="Every meta-code feature starts with a fixture under `meta/fixtures/` referenced by a verifiable claim.",
    because=(decisions.fixtures_define, engineering.admitted),
)
git_hooks = Placement(
    summary="Versioned Git hooks activated via `core.hooksPath`",
    path=".githooks",
    rule="Keep repository-owned commit hooks here rather than in local `.git/hooks`.",
    because=(governance.self_applied, engineering.fast_checks),
)
