from .._meta import GovernanceKind, Standard
from ..architecture import decisions, strategies
from ..requirements import facts, product, users
from ..requirements.features import engineering, governance, knowledge_system

english = Standard(
    summary="English only",
    rule="Write everything in English, every string included.",
    because=(product.briefing_read_whole, facts.english_cheapest),
    kind=GovernanceKind.WORKFLOW,
)
router_stays_router = Standard(
    summary="SKILL.md stays a router",
    rule="SKILL.md's description says only when to load the skill, because the user's global AGENTS.md loads it in every session.",
    because=(governance.always_loaded, facts.context_cost),
    kind=GovernanceKind.KNOWLEDGE,
)
by_moment = Standard(
    summary="Guidance by moment",
    rule="New guidance goes to the guide of the moment in a task it is needed, with one routing row, never to a guide by topic.",
    because=(strategies.routed_guidance,),
    kind=GovernanceKind.KNOWLEDGE,
)
one_home = Standard(
    summary="One home per rule",
    rule="A rule has one home, and another guide cites it with `see` instead of restating it.",
    because=(product.rot, facts.context_cost, governance.affected),
    kind=GovernanceKind.KNOWLEDGE,
)
edit_objects = Standard(
    summary="Objects, not rendered files",
    rule="Edit the objects and run `python -m knowledge render`; a rendered file edited by hand fails the check.",
    because=(knowledge_system.all_objects,),
    kind=GovernanceKind.KNOWLEDGE,
)
costs_not_exhortation = Standard(
    summary="Costs, not exhortation",
    rule="Phrase a rule as a cost made visible or as part of the work, because the reader serves only its instruction.",
    because=(users.instruction_only, governance.reasons),
    kind=GovernanceKind.KNOWLEDGE,
)
merge_first = Standard(
    summary="Merge before adding",
    rule="For each added item, name the existing item it was tried against for a merge; an item beside an unchanged neighbour is a missed merge.",
    because=(product.rot, product.knowledge_rot, engineering.complexity),
    kind=GovernanceKind.KNOWLEDGE,
)
verify = Standard(
    summary="Verification",
    rule="`.githooks/pre-commit` (via `core.hooksPath`) runs `knowledge check`, `black` and `ruff` on `meta/python` and `knowledge`, `basedpyright`, and `tsc`; after changing `meta/`, run `meta/test <fixture>[/<case>]`.",
    text="`tsc` reads fixtures that use the TypeScript meta-code as a project does, because a type that refuses a project's own objects passes a check of the meta-code alone.",
    because=(
        governance.self_applied,
        engineering.fast_checks,
        decisions.fixtures_define,
    ),
    kind=GovernanceKind.WORKFLOW,
)
