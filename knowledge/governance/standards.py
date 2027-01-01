from .._meta import GovernanceKind, Standard, control
from ..architecture import decisions, strategies
from ..requirements import facts, product, users
from ..requirements.features import engineering, governance, knowledge_system

english = Standard(
    summary="English only",
    rule="Write everything in English, every string included.",
    because=(product.briefing_read_whole, facts.english_cheapest),
    why="A string a project's own language would carry costs more to keep current and is read by no one, while every reader already reads English.",
    kind=GovernanceKind.WORKFLOW,
)
router_stays_router = Standard(
    summary="SKILL.md stays a router",
    rule="SKILL.md's description says only when to load the skill, because the user's global AGENTS.md loads it in every session.",
    because=(governance.loaded_first, facts.context_cost),
    why="A description that tells the agent how to work loads that guidance into every session of every project, whether its task needs it or not.",
    kind=GovernanceKind.KNOWLEDGE,
)
by_moment = Standard(
    summary="Guidance by moment",
    rule="New guidance goes to the guide of the moment in a task it is needed, with one routing row, never to a guide by topic.",
    because=(strategies.routed_guidance,),
    why="Guidance filed by topic is reached only when a reader already knows which topic holds it, while a moment is met in every task.",
    kind=GovernanceKind.KNOWLEDGE,
)
one_home = Standard(
    summary="One home per rule",
    rule="A rule has one home, and another guide cites it with `see` instead of restating it.",
    because=(control.knowledge_lean, facts.context_cost, governance.in_same_change),
    why="Two copies of one rule drift apart, so a change to one leaves the other stating what is no longer true.",
    kind=GovernanceKind.KNOWLEDGE,
)
edit_objects = Standard(
    summary="Objects, not rendered files",
    rule="Edit the objects and run `python -m knowledge render`; a rendered file edited by hand fails the check.",
    because=(knowledge_system.rendered_only,),
    why="A rendered file edited by hand disagrees with the objects it came from, and the next render silently overwrites the edit.",
    kind=GovernanceKind.KNOWLEDGE,
)
costs_not_exhortation = Standard(
    summary="Costs, not exhortation",
    rule="Phrase a rule as a cost made visible or as part of the work, because the reader serves only its instruction.",
    because=(users.instruction_only, governance.reasons),
    why="An agent obeys a bare rule as authority, while a stated cost lets it judge whether the rule still applies.",
    kind=GovernanceKind.KNOWLEDGE,
)
redesign_before_adding = Standard(
    summary="Redesign before adding",
    rule="Before adding an item beside an unchanged neighbour, rewrite their shared reason or redesign the section; at or near a limit, follow `guide over_limit` from purpose, never tightening wording.",
    because=(control.designed_first, control.knowledge_lean, engineering.complexity),
    why="Appending grows a heap, and tightening wording to fit keeps the heap only denser.",
    kind=GovernanceKind.KNOWLEDGE,
)
verify = Standard(
    summary="Verification",
    rule="`.githooks/pre-commit` (via `core.hooksPath`) runs `knowledge check`, `black` and `ruff` on `meta/python` and `knowledge`, `basedpyright`, and `tsc`; after changing `meta/`, run `meta/test <fixture>[/<case>]`.",
    text="`tsc` reads fixtures that use the TypeScript meta-code as a project does, because a type that refuses a project's own objects passes a check of the meta-code alone.",
    because=(
        governance.own_check,
        engineering.smallest,
        decisions.fixtures_define,
    ),
    why="A check the gate runs is one every change meets, while one a session remembers to run is skipped under load.",
    kind=GovernanceKind.WORKFLOW,
)
