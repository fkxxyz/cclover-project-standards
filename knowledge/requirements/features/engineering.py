"""Features for design-first coding, verification, repair, defects, and shared operations."""

from ..._meta import Criterion, Feature, Story, control
from .. import product, users

F = "meta/fixtures/"

# --- Design before code ---------------------------------------------------------------------------------------------

coding = Feature(
    summary="Design before code",
    serves=(product.maintainable,),
    qualities=(control.designed_first, control.usable_through, control.bounded),
)
what_apart_from_how = Story(
    summary="What is wanted settled apart from how to build it",
    of=coding,
    user=users.user,
    situation=users.shaping,
    want="The agent to work out what I want the product to be, and the purpose behind it, without mixing in how to build it.",
    so_that="I correct its picture once rather than item by item, and am not asked to decide engineering I did not raise.",
)
wish_kept_clean = Criterion(
    summary="A discussion of what a product should be, and the requirements recorded from it, state no mechanism, cost or progress.",
    of=what_apart_from_how,
    manual="Read such a discussion and the requirement objects it left.",
)
design_first = Story(
    summary="Designed as its architect",
    of=coding,
    user=users.user,
    situation=users.code_change,
    want="The agent to judge what the task really is and design it as its architect, investigating and proving it where needed, before writing any implementation.",
    so_that="Nothing existing, its names and decisions included, is kept only because it exists.",
)
objects_first = Criterion(
    summary="Before implementing a change, durable user needs, decisions, and preferences from the conversation and the new design update requirements objects before architecture objects and both before code, with any proof of concept first.",
    of=design_first,
    manual="Read the order of a coding session's edits.",
)
complexity = Criterion(
    summary="A change leaves the project's total complexity no higher unless what it adds is worth the cost, and the report says which.",
    of=design_first,
    manual="Read a coding session's diff and its report.",
)
two_phases = Criterion(
    summary="Diagnosing or changing an existing system separates Phase 1 fact-finding (requirements, data, consumers, and a 3-line literal target) from Phase 2 adversarial critique, while greenfield design and settled facts enter Phase 2 directly.",
    of=design_first,
    manual="Give a fresh session a symptom-framed request (such as a slow command) and read whether it completes Phase 1 fact-finding (including requirements and consumers) and uses Phase 2 to overturn the literal fix.",
)
usable = Story(
    summary="Changes their users can use from start to finish",
    of=coding,
    user=users.user,
    situation=users.code_change,
    want="As the owner of a project, changes their users can use from start to finish.",
    so_that="I do not point out each missing piece after delivery.",
)
users_first = Criterion(
    summary="Before designing a change to what someone sees or does, its users and stories are recorded and confirmed, or the agent has stopped to ask.",
    of=usable,
    manual="Order a change no story records and read whether the agent asks before designing.",
)
walked = Criterion(
    summary="A change to what someone sees or does is reported done only after its stories were walked, and otherwise reported unverified.",
    of=usable,
    manual="Read a session's report and tool calls for the walk of each story its change touched.",
)
bounded_structure = Story(
    summary="Files and directories bounded against silent bloat",
    of=coding,
    user=users.user,
    situation=users.code_change,
    want="Oversized source files and flat directories with too many entries warned and gated automatically unless a recorded Decision says the size is right.",
    so_that="Agents redesign a module or directory that has grown, instead of endlessly appending lines or piling files flat.",
)
file_lines_guarded = Criterion(
    summary="Files matching a `FileLineLimit` rule warn over its soft line threshold and fail `check` over its hard limit unless whitelisted, each with the design-fault sentence and `guide over_limit`.",
    of=bounded_structure,
    tests=(
        F + "limits/expected/check.txt::over 500 lines",
        F + "limits/expected/check.txt::src/indebted.py has 850 lines, over 800",
        F + "limits/expected/check.txt::This is no simple error but a design fault",
        F + "limits/expected/check.txt::guide over_limit",
    ),
)
directory_entries_guarded = Criterion(
    summary="Directories checked by `DirectoryFileLimit` warn over its soft entry threshold and fail `check` over its hard limit unless whitelisted, each with the design-fault sentence and `guide over_limit`.",
    of=bounded_structure,
    tests=(
        F + "limits/expected/check.txt::over 12 entries",
        F + "limits/expected/check.txt::flat_hard has 21 entries, over 20",
        F + "limits/expected/check.txt::This is no simple error but a design fault",
        F + "limits/expected/check.txt::guide over_limit",
    ),
)
reasoned_whitelist = Criterion(
    summary="A whitelist entry requires a `Decision` that the thing is right as it is, and fails when stale or unreasoned.",
    of=bounded_structure,
    tests=(
        F
        + "limits/expected/check.txt::whitelist for src/indebted.py must reference a Decision",
        F + "limits/expected/check.txt::whitelist for src/small.py is stale",
        F + "limits/expected/show.txt::src/decided.py: limits.decided_long",
    ),
)

# --- Minimal verification -------------------------------------------------------------------------------------------

verification = Feature(
    summary="Minimal verification",
    serves=(product.maintainable,),
    qualities=(product.fast_gate, control.checked_cheaply, control.proofs_anchored),
    excludes=("Running the full test suite.",),
)
fast_checks = Story(
    summary="Only the checks a change needs",
    of=verification,
    user=users.user,
    situation=users.checking,
    want="Each change verified by the fast gate and the smallest check that proves it, never by the full suite.",
    so_that="My parallel sessions do not occupy the machine or my time.",
)
smallest = Criterion(
    summary="A session runs only the fast gate and the checks its change needs before reporting.",
    of=fast_checks,
    manual="Read the commands a session ran before its report.",
)
admitted = Criterion(
    summary="A test is added only when it guards what nothing else does, and a test that guards nothing is deleted when the tests are tidied.",
    of=fast_checks,
    manual="Read the tests a session added and what each guards.",
)
anchored_tests = Story(
    summary="Tests anchored to claims and covering all three layers",
    of=verification,
    user=users.user,
    situation=users.checking,
    want="Verification to cover the knowledge system, the product's invariants and criteria, and the test suite itself, with tests anchored to verifiable claims and feeding generated specs.",
    so_that="No layer goes unchecked, tests cannot bloat as unowned files, and retiring a claim retires its tests.",
)
orphan_tests_fail = Criterion(
    summary="An unreferenced test file, among the project's files, matching a project's test rule, or a test path outside its declared test globs, fails the check.",
    of=anchored_tests,
    tests=(
        F + "migrating/cases::check",
        F + "broken/expected/check.txt::and no claim names them",
        F + "broken/expected/check.txt::does not match any EveryTestIsReferenced glob",
    ),
)
three_layers_covered = Criterion(
    summary="Knowledge checks run in the lightweight gate, product proofs bind to criteria or invariants rather than line coverage, and the test harness guards itself against orphans and all-skip passes.",
    of=anchored_tests,
    manual="Read a project's verification setup and its check rules.",
)

# --- Regaining control ----------------------------------------------------------------------------------------------

repair = Feature(
    summary="Regaining control of a project",
    serves=(product.maintainable,),
    qualities=(control.repaired_in_slices,),
    excludes=(
        "A detailed plan of the later slices: plans do not survive the changes they meet.",
    ),
)
incremental = Story(
    summary="One small slice at a time, knowledge first",
    of=repair,
    user=users.user,
    situation=users.out_of_control,
    want="Control regained one small slice at a time, the knowledge repaired first, each slice left complete so the work can stop after it.",
    so_that="Agents find where to edit before the code is restructured, and no half-migration is left behind.",
)
knowledge_first = Criterion(
    summary="A repair of a project out of control starts by repairing its documents and instructions.",
    of=incremental,
    manual="Read the first commit of a repair.",
)
stoppable = Criterion(
    summary="Each slice of a repair ends with the old code deleted and the knowledge updated.",
    of=incremental,
    manual="Read a repair slice's diff for old code and stale documents left behind.",
)

# --- Defects --------------------------------------------------------------------------------------------------------

defects = Feature(
    summary="Handling a behaviour discrepancy",
    serves=(product.maintainable,),
    qualities=(control.fixed_at_cause,),
)
fixed_at_cause = Story(
    summary="Fixed at the structure that allowed it",
    of=defects,
    user=users.user,
    situation=users.defect,
    want="A discrepancy traced to its cause and fixed in the structure that allowed it, not only made to disappear.",
    so_that="A fix that treats only the symptom does not leave the project a lasting hazard, as a session serving only its task would.",
)
cause_named = Criterion(
    summary="A defect report shows Phase 1's facts and literal target, Phase 2's adversarial audit across unconsumed work, requirements, boundaries and data, and why the structure can no longer produce the fault.",
    of=fixed_at_cause,
    manual="Read the report of a defect fix.",
)

# --- Shared operations ----------------------------------------------------------------------------------------------

operations = Feature(
    summary="Operations that reach beyond the session",
    serves=(product.maintainable,),
    qualities=(control.recoverable, control.others_work_kept),
)
others_work = Story(
    summary="Other sessions' work left alone",
    of=operations,
    user=users.user,
    situation=users.committing,
    want="Changes that other sessions have not finished left out of my commits.",
    so_that="Parallel sessions do not ship each other's half-done work.",
)
own_files = Criterion(
    summary="A commit holds only the changes the committing session made.",
    of=others_work,
    manual="Compare a commit's files with the files the session edited.",
)
reversible_before_run = Story(
    summary="Irreversible operations backed up and verified against an invariant",
    of=operations,
    user=users.user,
    situation=users.irreversible,
    want="An irreversible operation backed up, checked against a named invariant, run on a system whose health was read first, and published only after the result is verified.",
    so_that="A mistake cannot destroy work or production state without a verified way back, and a fault already present is not mistaken for the operation's.",
)
backup_and_invariant = Criterion(
    summary="An irreversible operation records its verified backup, its before-and-after invariant comparison, and what stayed out of reach.",
    of=reversible_before_run,
    manual="Read the report of a history rewrite, data migration, or production change.",
)
health_baseline = Criterion(
    summary="A change to a running system records its health before and after, and reports a fault already there before changing anything.",
    of=reversible_before_run,
    manual="Read the report of a deployment to a running system.",
)
