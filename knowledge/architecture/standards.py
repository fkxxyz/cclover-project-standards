from .._meta import Standard

english = Standard(summary="English only", rule="Write everything in English: every string is a prompt read by an agent with no memory of this project.")
router_stays_router = Standard(
    summary="SKILL.md stays a router",
    rule="SKILL.md's description says only when to load the skill, because the user's global AGENTS.md loads it in every session.",
)
by_moment = Standard(
    summary="Guidance by moment",
    rule="New guidance goes to the guide of the moment in a task it is needed, with one routing row, never to a guide by topic.",
)
one_home = Standard(summary="One home per rule", rule="A rule has one home, and another guide cites it with `see` instead of restating it.")
edit_objects = Standard(
    summary="Objects, not rendered files",
    rule="Edit the objects and run `python -m knowledge render`; a rendered file edited by hand fails the check.",
)
costs_not_exhortation = Standard(
    summary="Costs, not exhortation",
    rule="Phrase a rule as a cost made visible or as part of the work, because the reader serves only its instruction.",
)
merge_first = Standard(
    summary="Merge before adding",
    rule="For each added item, name the existing item it was tried against for a merge; an item beside an unchanged neighbour is a missed merge.",
)
verify = Standard(
    summary="Verification",
    rule="Before a commit run `python -m knowledge check`, and `meta/test` after changing the meta-code; the diff is the product.",
)
