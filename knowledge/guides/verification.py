from .._meta import Case, Guide, Point, Section
from .. import guides, skill
from ..requirements.features import engineering
from ..requirements import product, users

verification = Guide(
    summary="What to run, when to stop, and which tests to keep.",
    when=users.checking,
    title="Verification",
    why=(product.full_suites,),
    serves=(engineering.smallest,),
)

when_to_stop = Section(
    of=verification,
    summary="Run the least that proves it",
    items=(
        Point(
            "Before running anything, name the smallest check that proves the deliverable, and stop when it passes.",
            why=users.over_checks,
            more=(
                "A verdict on given content is final, in any worktree; content is everything the check reads, ignored files included.",
                "Between edits the smallest proof is enough, the project's required checks run at a commit, and after a failure only what failed runs again.",
            ),
        ),
        Point(
            "Never run the full suite, nor reach it check by check: not after a change, before a commit or to confirm health.",
            why=users.blocking_costs_more_than_bugs,
            more=(
                "Only a task about the suite itself, or the user's order, is an exception.",
            ),
        ),
        Point(
            "A failure you did not cause is the user's to decide: give the evidence and the costs of leaving and repairing it, and never bypass the gate.",
            why="Another session's unfinished work or a broken mainline is not yours to fix or work around.",
            more=(
                "When it does not block the commit, say in the commit or report which checks did not pass or run.",
            ),
            see=(lambda: guides.refactoring.deciding, lambda: skill.briefing),
        ),
    ),
)

make_time_visible = Section(
    of=verification,
    summary="Make time visible",
    items=(
        Point(
            "Time every check and report it, and report a slow existing check instead of repairing it unasked.",
            why=users.no_time_sense,
        ),
    ),
)

coverage = Section(
    of=verification,
    summary="What verification proves",
    items=(
        Point(
            "The gate proves the knowledge against the code, and tests prove criteria and invariants rather than line coverage.",
            why="Each proof answers for one claim, so an owner knows the project holds without rereading it.",
            more=(
                "Anchor every test to a verifiable claim, never a `Module`, declare its glob in `EveryTestIsReferenced`, and fail a run that skips everything.",
            ),
            see=lambda: guides.schema.connected,
        ),
    ),
)

layers = Section(
    of=verification,
    summary="Place a check by what it costs",
    items=(
        Case(
            when="Gate, every commit: format, lint, types, knowledge, fast deterministic proofs",
            do="Under 2 s is good and 10 s must be fixed",
            see=product.fast_gate,
        ),
        Case(
            when="Test group, when a change reaches what it proves",
            do="At most 5 s of one core per test and 20 s for the group",
        ),
        Case(
            when="Explicit test: valuable and impossible to make small",
            do="At most 30 s of CPU, run only when the user authorizes that named test",
        ),
        Case(
            when="Throwaway: a one-off equivalence or migration proof",
            do="Outside the repository, deleted once its conclusion is reported or recorded",
        ),
        Point(
            "A test over its layer's limit is shrunk, split into its own group or moved to explicit, never deleted to fit or given a higher limit.",
            why="The limit belongs to the layer, and the proof is still owed.",
        ),
        Point(
            "Run what the change owes by what each check reads, through the project's selector or the proofs on the touched claims, in one process.",
            why="Your sense of relevance is not evidence, and parallel runs take cores others use.",
        ),
    ),
)

admitting = Section(
    of=verification,
    summary="Admitting a test",
    items=(
        Point(
            "Add a test only where no proof covers the risk, choosing the lowest that holds the invariant: type or schema, gate rule, pure check, integration.",
            why="Test count and run time grow only when capability grows.",
            more=(
                "It fails without your change and under a real defect, with no fixed wait, real network or clock unless that is the contract.",
                "Retire what it makes redundant in the same change, and mechanize an invariant or a fault seen twice, never a preference.",
            ),
            see=lambda: guides.coding.whole,
        ),
    ),
)

tidy_tests = Section(
    of=verification,
    summary="Tidying tests",
    items=(
        Point(
            "Tidy tests only on the user's instruction, apart from feature work, keeping the cheapest sufficient proof of each invariant.",
            why="A test that fails only in a wide run, or that nothing anchors, costs every session.",
            more=(
                "Time them first, fix or retire an unstable one instead of retrying or skipping it, and report time and count before and after.",
                "Look for shared causes: giant fixtures, fakes copying production logic, fixed delays and unreasoned serial order.",
            ),
        ),
    ),
)
