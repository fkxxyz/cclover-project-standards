from .._meta import Case, Guide, Point, Section, Step
from .. import guides, skill
from ..requirements.features import engineering
from ..requirements import product, users

verification = Guide(
    summary="What verification must cover, cost layers, when to stop, admitting and anchoring tests, and tidying tests.",
    when=users.checking,
    title="Verification",
    why=(
        product.full_suites,
        users.no_time_sense,
        users.over_checks,
        users.blocking_costs_more_than_bugs,
        "Verification lets an owner know the project still holds without rereading it, where each proof answers for one invariant so control survives growth.",
        "Its real cost is repetition across parallel sessions and worktrees: rechecking unchanged content, rerunning everything after one fix, chasing another's failure, or keeping a one-off check forever.",
    ),
    serves=(engineering.smallest,),
)

coverage = Section(
    of=verification,
    summary="What verification must cover",
    items=(
        "Verification covers three layers: the knowledge system itself, the product's criteria and invariants, and the test suite itself.",
        Point(
            "The knowledge layer runs in the lightweight gate, checking that objects match the code, rendered files match their objects, and no collected object is orphaned.",
            why="Without it, knowledge drifts silently and bends every later session's decisions.",
            see=lambda: guides.schema.connected,
        ),
        Point(
            "The product layer proves criteria, contracts, and invariants rather than chasing line coverage.",
            why="Line coverage rewards running code without proving a contract, whereas binding proofs to claims leaves every unchecked criterion visible as a gap.",
            more=(
                "Tests are first-class knowledge, not throwaway scaffolding: `requirements` derives verification status from them, and generated specifications can cite them.",
            ),
        ),
        Point(
            "The test suite guards itself structurally: every test is anchored to a verifiable claim, never to a `Module`, and a run where every test was skipped fails.",
            why="Only verifiable claims (`Criterion`, `Quality`, `Constraint`, `Scenario`, `Concept`, `Decision`, `Rule`) state what is being proved, whereas a `Module` is a structural noun that becomes a catch-all drawer.",
            more=(
                "Declare `EveryTestIsReferenced(glob, unmigrated=...)` so unreferenced test files fail the gate, legacy files warn until migrated, and fake paths outside declared globs fail.",
                "When a claim is retired, its anchored tests become orphans in the same check so they leave with it.",
            ),
            see=lambda: guides.schema.connected,
        ),
    ),
)

when_to_stop = Section(
    of=verification,
    summary="When to stop",
    items=(
        Point(
            "Before running anything, name the layer and the smallest check that proves the deliverable, and stop when it passes with no second check to be sure.",
        ),
        Point(
            "Run only the checks you judge your change must run, because no tool decides that reliably and a check run for safety's sake is a cost without evidence.",
            why=users.over_checks,
        ),
        Point(
            "A verdict on given content is final: do not check the same content again, in any worktree.",
            more=(
                "Content is everything the check reads, so a check reading an input outside the versioned tree, such as an ignored list or environment file, names it or its verdict is not final.",
            ),
        ),
        Point(
            "Never run the full suite, and never reach it by naming every check one by one: not after a change, not before a commit, and not to confirm health.",
            why=users.blocking_costs_more_than_bugs,
            more=(
                "The user accepts the risk of a missed failure in exchange for the time an over-cautious rerun costs across parallel sessions.",
                "Only a task whose subject is the test suite itself, or an explicit user order, is an exception.",
            ),
        ),
        Point(
            "Run a project's required checks at a commit, not after every edit; between edits the smallest check that proves the work is enough.",
        ),
        Point(
            "Fix any failure your change caused, then rerun only the checks that failed and never force a rerun of what already passed.",
        ),
        Point(
            "A failure you did not cause (another session's uncommitted work, a check broken on mainline, or a missing native capability) is not yours to fix or work around, but yours to put to the user.",
            more=(
                "Report the evidence that your change did not cause it, what leaving it costs, what repairing it costs, and your recommendation, citing any prior recorded decision instead of raising it again.",
                "If it does not block the commit, state in the commit message or report which checks did not pass or run and why.",
                "If a commit hook or gate blocks on an anomaly you did not cause, stop and put it to the user rather than bypassing the hook.",
            ),
            see=(
                lambda: guides.reporting.found,
                lambda: guides.refactoring.deciding,
                lambda: skill.briefing,
            ),
        ),
    ),
)

layers = Section(
    of=verification,
    summary="Which layer a check belongs to, and what to do when it is too slow",
    opens="you decide which layer a check or a test belongs to, or a check is over its time",
    items=(
        "The layer decides the cost, and the cost decides the layer: place a check by what it costs, never by its subject.",
        Case(
            when="Lightweight gate (commit hook, every commit): formatting, lint, types, knowledge checks, fast deterministic proofs",
            do=product.fast_gate.target,
            see=product.fast_gate,
        ),
        Case(
            when="Test group (project selection, when a change reaches what it proves)",
            do="At most 5 s of CPU on one core per test and 20 s for the group, startup included",
        ),
        Case(
            when="Explicit test (user-named only, for a valuable proof that cannot be made small)",
            do="At most 30 s of CPU per test; never start it unasked because it occupies cores shared with other sessions",
        ),
        Case(
            when="Throwaway test (one-off equivalence proof for a refactor or migration)",
            do="No limit, runs in a temporary directory outside the repository, and is deleted once its conclusion is recorded",
        ),
        Point(
            "The limit belongs to the layer, and no declaration raises it.",
            more=(
                "Shrink a test over its limit to the smallest input that still kills the bug, split it into its own group, or move it to the explicit layer, never deleting a proof just to meet a limit.",
            ),
        ),
        Point(
            "An explicit test needs the user's authorization before running.",
            why="It occupies cores the user and other sessions are working on, so name which one you would run and why, and wait.",
            more=(
                "A growing suite outruns grouping, so the few tests that cost most and answer one specific scenario are set apart in this layer.",
                "The user's authorization is the barrier that stops an agent running one only because the module it just changed looks related.",
            ),
        ),
        Point(
            "A throwaway test never enters the repository.",
            why="An equivalence proof compares against the old implementation or its frozen output, so committing it keeps the replaced mechanism alive.",
            more=(
                "Run it in a temporary directory outside the project, delete it once it has answered, and keep only its conclusion in the report or in an `Evidence` object when a later reader would act differently.",
                "What enters the repository is a proof of the invariant the new code must hold, admitted at its own cost.",
            ),
        ),
        Point(
            "What a change owes is decided by what each check reads against what the change touched, never by your sense of relevance.",
            more=(
                "Use the project's selector when it has one; otherwise run the proofs named on the verifiable claims and criteria the touched modules satisfy, choosing and anchoring the cheapest sufficient test when none is named.",
                "When your change risks something no owed check proves, still run only what is owed and report the gap with the proof you would add.",
            ),
        ),
        Point(
            "Keep checks light on the shared machine: run one process and never raise parallelism to finish faster.",
            more=(
                "In a repository with many parallel sessions, prefer deterministic cost signals such as instruction counters or single-core CPU time over noisy wall-clock tuning.",
            ),
        ),
    ),
)

make_time_visible = Section(
    of=verification,
    summary="Make time visible",
    items=(
        Point(
            "Wrap every check in `time`, read the number, and put it in the report, such as `lightweight gate 2.1 s, 2 targeted tests 0.8 s`.",
            why=users.no_time_sense,
        ),
        Point(
            "Report a pre-existing check over its layer's limit rather than repairing it unasked.",
            why="Repairing slow checks belongs to a tidy-tests instruction from the user, not to feature work.",
            see=lambda: tidy_tests,
        ),
    ),
)

admitting = Section(
    of=verification,
    summary="Admitting a test",
    opens="you add a test",
    items=(
        Step(
            "Search existing tests for a proof of the same behaviour.",
            how="If one exists and is sufficient, add nothing.",
        ),
        Step(
            "Choose the cheapest sufficient primary proof at the lowest level that fully establishes the invariant.",
            how="Prefer in order: impossible by type or schema, rejected by the lightweight gate at commit, a pure in-process check, then an integration or end-to-end test only for a real boundary or failure mode.",
            more=(
                "A declarative proof such as a type, schema, or rule also documents the structure in the briefing, whereas a behaviour test proves a fact without stating it.",
                "Mechanize an invariant or a fault that appeared twice in one shape, never a preference.",
            ),
            see=lambda: guides.coding.replace_not_add,
        ),
        Step(
            "Anchor the test to the verifiable claim it proves.",
            how="Attach it to the `Criterion`, `Quality`, `Constraint`, `Scenario`, `Concept`, `Decision`, or `Rule` it guards, never to a `Module`.",
            more=(
                "Test private helpers through their outer boundary; when a pure algorithm genuinely needs direct unit tests, place them on the claim the algorithm serves rather than inventing micro-architecture objects.",
            ),
        ),
        Step(
            "Prove the test is real and deterministic.",
            how="Confirm it fails without your change and would fail under a real defect: a test no plausible mutation can break is not a proof.",
            more=(
                "Use no fixed waits, real network, wall clock, or large I/O unless that is the contract under test.",
            ),
        ),
        Step(
            "Keep it inside its layer's limit.",
            how="A test over the test-group limit does not go in as is: shrink it or move it to the explicit layer under the claim it guards.",
            more=(
                "Splitting a slow group buys headroom only as a stopgap; governing admission and retiring overlap is what stops bloat.",
            ),
        ),
        Step(
            "Keep one-off checks throwaway.",
            how="A check needed once, such as old-versus-new parity or a one-time migration read-back, stays outside the repository.",
        ),
        Step(
            "Retire anything your change made redundant, in the same change.",
            how="Test count and run time grow only when capability grows, and a regression test per bug is added only when no existing proof covers the risk.",
        ),
    ),
)

tidy_tests = Section(
    of=verification,
    summary="Tidy tests",
    opens="you tidy or remove tests",
    items=(
        "Run when the user instructs it or approves a report's suggestion, and commit apart from feature work.",
        Step(
            "Measure.",
            how="Time each test or file under normal machine load, rank by time, and list each layer's total and slowest contributors.",
        ),
        Step(
            "Find the unstable.",
            how="A test that passes alone and fails in a wider run, or depends on order, load, or timing, is defective: fix the cause or retire it, never hide it behind retry or skip.",
        ),
        Step(
            "Audit anchoring and overlap.",
            how="List every unanchored orphan test and, for each important invariant, map every proof across unit, contract, integration, end-to-end, parity, migration, and manual checks.",
        ),
        Step(
            "Decide per proof: retain, migrate, or retire.",
            how="Retain the cheapest sufficient proof or a genuinely different boundary, migrate to a faster level that still establishes the contract, and retire overlap or unanchored orphans.",
            more=(
                "Keep an integration test when no lower level establishes the real contract, because a fast but insufficient proof is not an improvement.",
            ),
        ),
        Step(
            "Rebuild the layers to their limits.",
            how="Keep fast deterministic proofs in the lightweight gate and test groups, move valuable heavy proofs to the explicit layer under their claims, and remove one-time proofs from the repository.",
        ),
        Step(
            "Look for shared causes.",
            how="Check for giant shared fixtures, fakes copying production logic, mixed-purpose files, names diverging from behaviour, expensive workspace setup, fixed delays, and unreasoned serial order or single-worker flags.",
        ),
        Step(
            "Report the delta.",
            how="State each layer's time and test count before and after, and list what was retired by reason.",
        ),
    ),
)
