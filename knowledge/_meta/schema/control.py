"""What the skill requires of every project so that it stays under control, carried with the meta-code: a rule rests on the
one it protects, instead of each project restating it or asking its user for it."""

from .requirements import Quality, QualityKind

under_control = Quality(
    summary="The project stays under control across sessions, in its code and in its knowledge.",
    kind=QualityKind.MAINT,
    target="A small task needs little exploration before the agent knows where to edit, and no tidying waits for the user to order it.",
).carried_by(__file__)


def _part(summary: str, target: str) -> Quality:
    return Quality(
        summary=summary,
        kind=QualityKind.MAINT,
        target=target,
        refines=under_control,
    ).carried_by(__file__)


# --- code -----------------------------------------------------------------------------------------------------------

bounded = _part(
    "Files and directories stay small, because what only grows costs every reader until no one changes it safely.",
    "Size limits warn and then fail, except where a recorded reason says the size is right.",
)
nothing_unused = _part(
    "Nothing stays that nothing uses, because dead code is still read, searched and maintained.",
    "Every code file is reached from something declared.",
)
designed_first = _part(
    "A change is designed before it is written and leaves the project no more complex unless what it adds is worth it.",
    "Each report says what the change added and why that is worth its cost.",
)
usable_through = _part(
    "A change to what someone uses works from start to finish, so its user does not have to point out each missing piece.",
    "Each story the change touches is walked through the real interface, or reported unverified.",
)
fixed_at_cause = _part(
    "A defect is fixed in the structure that allowed it, so the same fault does not return in another place.",
    "Each defect report names the cause and why the structure can no longer produce it.",
)
repaired_in_slices = _part(
    "A repair goes one slice at a time and leaves none half migrated, so the work can stop after any slice.",
    "Each slice ends with the old code deleted and the knowledge current.",
)
checked_cheaply = _part(
    "A change is verified by the smallest check that proves it, so parallel sessions do not wait on each other's checks.",
    "A session runs the fast gate and only the checks its change owes.",
)
proofs_anchored = _part(
    "Every test proves a stated claim, so it leaves with the claim and the suite does not only grow.",
    "A test file that no claim names fails the check.",
)

# --- shared work ----------------------------------------------------------------------------------------------------

recoverable = _part(
    "An operation that cannot be undone is backed up and checked against an invariant before its result is published.",
    "Its record names the backup and the comparison before and after.",
)
others_work_kept = _part(
    "Sessions working at once neither overwrite nor ship each other's unfinished work.",
    "A commit holds only the changes its own session made.",
)
choices_surfaced = _part(
    "A trade-off of effort, priority or risk reaches the user instead of being taken unseen.",
    "Each report names the choices made for the user.",
)
losses_seen = _part(
    "The user sees the project losing control while it happens, not after.",
    "Each report names the debt and knowledge problems the change added or found.",
)

# --- knowledge ------------------------------------------------------------------------------------------------------

found_directly = _part(
    "A session finds what binds a change from the briefing and a query, without exploring.",
    "Every top-level path belongs to a module, and every node the briefing reaches stays within the node limit.",
)
agents_guided = _part(
    "What is built for an agent is reached through a guide, because an agent remembers nothing from earlier sessions.",
    "An agent's story that no guide or page serves fails the check.",
)
knowledge_true = _part(
    "The project's knowledge states what is true now, because what is stale is still believed.",
    "What a check can compare with the code is checked, and no document goes unnamed.",
)
knowledge_lean = _part(
    "Knowledge holds each fact once and only what a reader cannot derive, because what bloats the context buries what matters.",
    "Every node stays within the node limit, and what nothing rests on leaves.",
)
reasons_given = _part(
    "Every rule and choice carries its reason, so it can be questioned and retired when the reason ends.",
    "A rule or choice that gives no reason, or says no why, fails the check.",
)
learning_kept = _part(
    "What a session learns that still holds a month later is written where the next session finds it.",
    "The user no longer orders knowledge to be written down.",
)
machine_apart = _part(
    "The repository holds nothing of one machine or deployment, and a session still finds those facts without asking.",
    "No tracked file names a host, address or local path, and a standard routes to the ignored file that does.",
)
need_traced = _part(
    "Everything built traces to someone who needs it, so nothing is kept for nobody.",
    "A choice whose reasons reach no confirmed requirement fails the check.",
)
boundary_stated = _part(
    "Who uses the product from outside, and through what, is stated, so a change at that boundary knows whom it affects.",
    "Every user and agent is represented by a party at the system boundary.",
)
goals_approached = _part(
    "The design says how each goal is met, so no goal is left to chance and no approach outlives its purpose.",
    "Every goal is served by a strategy, and every strategy serves a goal.",
)
