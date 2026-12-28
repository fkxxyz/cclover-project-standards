"""Why the skill exists: the problems its users have and what must solve them. What an agent inferred and no user has
confirmed is marked provisional."""

from .._meta import Goal, Problem, Quality, QualityKind

rot = Problem(
    summary="A session serves only the instruction it was given, so documents, code and tests only grow, go stale and duplicate until the project cannot be maintained."
)
lost_control = Problem(
    summary="As a project grows, a small change needs wide exploration before the agent knows where to edit, which shows as the tokens one task consumes."
)
knowledge_rot = Problem(
    summary="Knowledge goes wrong silently: it bloats until what matters is buried, restates what the code says, and states rules without reasons that agents then obey as authority."
)
drifting_prose = Problem(
    summary="Prose an agent maintains grows special cases and needless detail, and nothing fails when it drifts from the code it describes."
)
forgotten = Problem(
    summary="What a session learned, such as a failed attempt, a convention in practice, or the user's purpose, is lost unless the user orders it written down."
)
over_recorded = Problem(
    summary="An agent writes whatever it found in a session into the repository as if it were lasting, so the repository fills with stale state and its commits churn with corrections."
)
full_suites = Problem(
    summary="Every session runs the full test suite while many sessions work in parallel, which occupies the machine and costs the user minutes each time."
)

maintainable = Goal(
    summary="Keep any software project an agent works in under control across sessions, in its code and in its knowledge.",
    text=(
        "Each task designs before it codes, verifies minimally, updates the knowledge its change affects, and reports the debt and knowledge problems it introduced or found.",
        "Judgment is the agent's and trade-offs are the user's, so the skill makes costs visible rather than deciding them.",
    ),
    solves=(
        rot,
        lost_control,
        knowledge_rot,
        drifting_prose,
        forgotten,
        over_recorded,
        full_suites,
    ),
    metrics=(
        "A small task needs little exploration before the agent knows where to edit, as the locating cost each report states shows.",
        "The user no longer orders the tidying, recording or repair of knowledge that the change itself should have done.",
    ),
)

briefing_read_whole = Quality(
    summary="A session reads the knowledge it needs in full, and what matters is not buried, so it judges correctly.",
    text=(
        "Fewer tokens serve this, and where saving words conflicts with saying it clearly, clarity wins.",
        "All knowledge is disclosed as a tree the reader descends only where its task leads, never as a flat list, a page or a truncated output.",
    ),
    kind=QualityKind.UX,
    target="Each agent-facing node stays within 6000 characters, measured by the check.",
)
fast_gate = Quality(
    summary="The gate every change runs is fast enough that parallel sessions do not occupy the machine.",
    kind=QualityKind.PERF,
    target="Within 1 s is excellent, 2 s good, 5 s poor, and 10 s must be fixed.",
)
fast_briefing = Quality(
    summary="A session gets the briefing without a long wait, however large the project, because every session starts by waiting for it.",
    kind=QualityKind.PERF,
    target="Half a minute on a project of about 2,800 files is unacceptable, and no smaller bound is set.",
)
