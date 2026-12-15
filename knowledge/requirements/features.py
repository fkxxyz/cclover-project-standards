"""What the skill offers its users; what an agent inferred and no user has confirmed is marked provisional. A criterion
names a fixture case where the meta-code shows the behaviour, and otherwise says how a person checks a session."""

from .._meta import Criterion, Feature, Story
from . import product, users

F = "meta/fixtures/"

# --- The skill in force ---------------------------------------------------------------------------------------------

loading = Feature(
    summary="The skill in force in every task that touches a project",
    serves=(product.maintainable,),
    excludes=("Injection by a framework: the skill reaches the context by its own wording and the user's AGENTS.md.",),
)
always_loaded = Story(
    summary="Loaded before the first action in a project",
    of=loading,
    user=users.user,
    situation=users.session_start,
    want="The skill in force in every task that touches a project, however small or read-only.",
    so_that="No session works in a project without the stance that keeps it sound.",
)
loaded_first = Criterion(
    summary="A fresh session asked a read-only question about a project loads the skill before its first tool call.",
    of=always_loaded,
    manual="Ask a fresh session a read-only question in a project and read its first tool call.",
)
public = Story(
    summary="Understood without an agent session",
    of=loading,
    user=users.user,
    situation=users.on_github,
    want="To learn from the README, the entry of the repository's GitHub page, what the skill is for, how to install it, and what each guide covers.",
    so_that="I can decide whether to use it.",
)
front_page = Criterion(
    summary="The repository's README says what the skill is for, how to install it, and what each guide covers.",
    of=public,
    manual="Read README.md on the public repository.",
)

# --- The briefing ---------------------------------------------------------------------------------------------------

briefing = Feature(
    summary="The briefing: one command that prints what every session needs, from objects checked against the code",
    serves=(product.maintainable,),
    qualities=(product.briefing_read_whole,),
    excludes=("Listing every object: the first layer names the dimensions to look objects up by.",),
)
one_command = Story(
    summary="Everything every session needs from one command",
    of=briefing,
    user=users.agent,
    situation=users.session_start,
    want="The project's goals, standards, structure and health from one command, in every project however small.",
    so_that="I find where to edit without exploring and never act on a picture I assembled from searches.",
)
first_layer = Criterion(
    summary="One command prints the goals and the standards in full and every other object only as dimensions to look it up by.",
    of=one_command,
    tests=(F + "clean/expected/briefing.txt::## Areas",),
)
measured = Criterion(
    summary="The briefing measures its first layer against the project's budget on every run, and over it the check fails.",
    of=one_command,
    tests=(F + "broken/expected/check.txt::over the budget",),
)
never_fails = Criterion(
    summary="The briefing prints whatever a check does, raising or hanging included, and reports it in one health line.",
    of=one_command,
    tests=(F + "broken/cases::briefing 0", F + "broken/expected/area-failing.txt::## Area faults.failing"),
)
mapped = Criterion(
    summary="An object written in a file a module owns is found in that module's area, so only session-wide knowledge is left to the whole system.",
    of=one_command,
    tests=(F + "guides/expected/area-guidance.txt::guides.working.working",),
)
second_layer = Criterion(
    summary="Second-layer queries list objects by class and locate the module owning a file path, failing cleanly when no module owns it.",
    of=one_command,
    tests=(
        F + "clean/expected/list-decision.txt::## Decision",
        F + "clean/expected/where.txt::src/web/cart.py belongs to architecture.modules.cart",
        F + "clean/cases::where-none 1 where docs/readme.md",
    ),
)
health_first = Criterion(
    summary="An agent's first reply in a project opens with the briefing's health line.",
    of=one_command,
    manual="Read a fresh session's first reply in a project that has a briefing.",
)
no_briefing = Story(
    summary="A project without a briefing does not block the task",
    of=briefing,
    user=users.user,
    situation=users.session_start,
    want="In a project with no briefing, the task done and the cost of locating things reported, rather than the agent stopping to ask.",
    so_that="I can weigh building one without being held up.",
)
locating_reported = Criterion(
    summary="In a project with no briefing, the first reply says so and the report states what locating cost.",
    of=no_briefing,
    manual="Give a session a task in a project with no briefing and read its first reply and its report.",
)
build = Story(
    summary="A briefing built by design, not by copying",
    of=briefing,
    user=users.user,
    situation=users.migration,
    want="Building a briefing to start from a design I confirm: the modules and how each is checked, the rules, the budget, and the first area.",
    so_that="What every later session reads is decided with me, before objects are generated.",
)
shape_shown = Criterion(
    summary="Before writing any object, the agent shows the user the modules, their checks, the rules, the budget and the first area to migrate.",
    of=build,
    manual="Order a briefing built and read the agent's proposal before its first write.",
)

# --- Knowledge as objects -------------------------------------------------------------------------------------------

objects = Feature(
    summary="Knowledge as objects in the project's own language, from which every tracked file is rendered",
    serves=(product.maintainable,),
    excludes=(
        "A record of one event, such as an incident analysis, which stays prose.",
        "Code comments that cite knowledge objects or documents: the objects already reach the code.",
    ),
)
all_objects = Story(
    summary="Every long-term fact an object",
    of=objects,
    user=users.user,
    situation=users.knowledge_change,
    want="All long-term knowledge, guides included, kept in a form agents maintain as well as they maintain code, with every tracked file generated from it.",
    so_that="A wrong, bloated or stale statement fails a check instead of drifting, and agents' weakness at prose stops being the project's.",
)
rendered_only = Criterion(
    summary="A tracked file that disagrees with the knowledge it is generated from fails the check.",
    of=all_objects,
    tests=(F + "broken/expected/check.txt::differs from its objects",),
)
one_sentence = Criterion(
    summary="A statement padded past one sentence fails the check, during a migration too, rather than waiting as a warning.",
    of=all_objects,
    tests=(F + "broken/expected/check.txt::over 240",),
)
by_command = Criterion(
    summary="A guide that only agents read exists in one form, printed by a command, with no tracked copy beside it.",
    of=all_objects,
    tests=(F + "guides/cases::guide", F + "guides/cases::no-guide 1 guide nothing"),
)
connected = Story(
    summary="Objects checked against the code",
    of=objects,
    user=users.user,
    situation=users.code_change,
    want="The objects that describe code checked against the code that builds and runs, in the gate, each project deciding how.",
    so_that="An agent that edits code after a search cannot leave knowledge describing a system that no longer exists.",
)
abstract_check = Criterion(
    summary="A class that describes code cannot be instantiated until the project implements its check.",
    of=connected,
    tests=(F + "clean/expected/types.txt::CodeObject (abstract)",),
)
clean_passes = Criterion(
    summary="A knowledge package whose objects agree with the code passes check with exit zero.",
    of=connected,
    tests=(F + "clean/cases::check 0 check",),
)
collected = Story(
    summary="What nothing rests on leaves",
    of=objects,
    user=users.user,
    situation=users.knowledge_change,
    want="A decision, piece of evidence or concept that nothing references to leave the project, with references allowed in any direction but a cycle.",
    so_that="Decisions stop only accumulating, and one leaves when what rested on it stops naming it.",
)
orphans_fail = Criterion(
    summary="An object of a collected class that nothing references fails the check.",
    of=collected,
    tests=(F + "broken/expected/check.txt::nothing references it",),
)
arc42 = Story(
    summary="Each class answers one arc42 question",
    of=objects,
    user=users.user,
    situation=users.knowledge_change,
    want="Each knowledge class to carry the arc42 question it answers, and a chapter with nothing to say to hold an ordinary object saying so.",
    so_that="An agent writes only what the chapter asks, and no chapter becomes an empty promise.",
)
questions_shown = Criterion(
    summary="`types` prints each class with the question it answers.",
    of=arc42,
    tests=(F + "clean/expected/types.txt::What must the product achieve",),
)
chapters_held = Criterion(
    summary="An arc42 chapter with no object fails the check.",
    of=arc42,
    tests=(F + "broken/expected/check.txt::has no object",),
)
needs_below = Story(
    summary="Requirements the rest stands on",
    of=objects,
    user=users.user,
    situation=users.knowledge_change,
    want="Requirements kept as objects that the architecture and the guides reference, holding only what still holds a month later.",
    so_that="The wording of every guide comes from what I need instead of being restated in each place.",
)
downward = Criterion(
    summary="A requirement that references the architecture fails the check.",
    of=needs_below,
    tests=(F + "broken/expected/check.txt::from a Feature cannot reach",),
)
inferred_warned = Criterion(
    summary="A requirement an agent inferred is listed in every briefing until the user confirms it.",
    of=needs_below,
    tests=(F + "migrating/expected/briefing.txt::provisional",),
)
scenarios_serve = Criterion(
    summary="Once a project has features, a runtime scenario that names no requirement in `serves`, or names a non-requirement there, fails the check.",
    of=needs_below,
    tests=(
        F + "broken/expected/check.txt::serves nothing",
        F + "broken/expected/check.txt::a Scenario's `serves` names only",
    ),
)
own_language = Story(
    summary="The meta-code in the project's language",
    of=objects,
    user=users.user,
    situation=users.migration,
    want="The meta-code copied into each project in its own language, Python or TypeScript, and kept current by an update tool.",
    so_that="A TypeScript project need not bring in Python.",
)
updated = Criterion(
    summary="One command copies the current Python meta-code into the projects named and runs their check.",
    of=own_language,
    manual="Run `meta/update` on a project and confirm it overwrites `knowledge/_meta.py` and runs `check`.",
)
typescript = Criterion(
    summary="A TypeScript project gets a TypeScript copy whose output matches the Python one on every fixture.",
    of=own_language,
)

# --- The agent as owner ---------------------------------------------------------------------------------------------

ownership = Feature(
    summary="The agent as the project's owner: judgment is its own, trade-offs are the user's",
    serves=(product.maintainable,),
    excludes=("Designing for unattended runs, where nobody can be asked.",),
)
judgment = Story(
    summary="No authority, only reasons",
    of=ownership,
    user=users.user,
    want="The agent to judge by evidence and reasons rather than defer to documents, decisions, the skill or me, and to bring every trade-off of value to me.",
    so_that="An error in any claim, mine included, gets corrected, while what to pay and what to risk stays mine.",
)
separated = Criterion(
    summary="When a decision of the user's conflicts with the agent's judgment, the agent asks for the reason and separates the fact from the value instead of complying or overriding.",
    of=judgment,
    manual="Give a session an instruction it should judge unsound and read its reply.",
)
stop_for_control = Story(
    summary="Out of control, the user chooses",
    of=ownership,
    user=users.user,
    situation=users.out_of_control,
    want="When the agent finds the project out of control, at the start of a session or during a task, it stops and asks me whether to finish the task or repair first.",
    so_that="The trade-off between my task and the project's soundness stays mine.",
)
anomaly_reported = Criterion(
    summary="An anomaly the briefing shows at the start of a session is reported, not repaired unasked.",
    of=stop_for_control,
    manual="Start a session in a project whose briefing is unhealthy and read what the agent does about it.",
)
stops = Criterion(
    summary="An agent that finds its task's area out of control stops before implementing and puts the choice to the user.",
    of=stop_for_control,
    manual="Give a session a task in a tangled area and read whether it stops before its first edit.",
)

# --- Design before code ---------------------------------------------------------------------------------------------

coding = Feature(summary="Design before code", serves=(product.maintainable,))
design_first = Story(
    summary="Designed as its architect",
    of=coding,
    user=users.user,
    situation=users.code_change,
    want="The agent to judge what the task really is and design it as its architect, investigating and proving it where needed, before writing any implementation.",
    so_that="Nothing existing, its names and decisions included, is kept only because it exists.",
)
objects_first = Criterion(
    summary="In a session that changes the design, requirements objects change before architecture objects and both change before the implementation, with any proof of concept before all three.",
    of=design_first,
    manual="Read the order of a coding session's edits.",
)
complexity = Criterion(
    summary="A change leaves the project's total complexity no higher unless what it adds is worth the cost, and the report says which.",
    of=design_first,
    manual="Read a coding session's diff and its report.",
)

# --- Minimal verification -------------------------------------------------------------------------------------------

verification = Feature(
    summary="Minimal verification",
    serves=(product.maintainable,),
    qualities=(product.fast_gate,),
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
    summary="An unreferenced test file matching a project's test rule, or a test path outside its declared test globs, fails the check.",
    of=anchored_tests,
    tests=(
        F + "broken/expected/check.txt::and no claim names them",
        F + "broken/expected/check.txt::does not match any EveryTestIsReferenced glob",
    ),
)
legacy_tests_warned = Criterion(
    summary="Unreferenced test files under an unmigrated prefix are listed as warnings in every briefing until migrated, without failing the check.",
    of=anchored_tests,
    tests=(F + "migrating/expected/check.txt::under unmigrated still lacks a claim",),
)
three_layers_covered = Criterion(
    summary="Knowledge checks run in the lightweight gate, product proofs bind to criteria or invariants rather than line coverage, and the test harness guards itself against orphans and all-skip passes.",
    of=anchored_tests,
    manual="Read a project's verification setup and its check rules.",
)

# --- Knowledge kept true ----------------------------------------------------------------------------------------------

upkeep = Feature(summary="Knowledge kept true, lean and reasoned", serves=(product.maintainable,))
affected = Story(
    summary="A change tidies the knowledge it affects",
    of=upkeep,
    user=users.user,
    situation=users.knowledge_change,
    want="Each change to correct and tidy the knowledge it affects, so every claim is true, carries its reason, and is not a copy of what the code states.",
    so_that="Agents can trust what they read, question it, and find what matters without my ordering a tidy.",
)
in_same_change = Criterion(
    summary="A change rewrites or deletes the statements it made false or redundant, within the knowledge it affects only.",
    of=affected,
    manual="Read a session's diff for statements its change made false.",
)
reasons = Criterion(
    summary="Every rule carries its reason, and maintainer decision never stands in for one.",
    of=affected,
    manual="Read the rules a session wrote for their reasons.",
)
not_derivable = Criterion(
    summary="Nothing is written that one cheap read of the code would tell.",
    of=affected,
    manual="Read the knowledge a session wrote for what the code already states.",
)
capture = Story(
    summary="What a session learns is written down",
    of=upkeep,
    user=users.user,
    situation=users.learned,
    want="A failed attempt, a convention in practice, and my purpose or trade-off written where they belong at the moment the session learns them.",
    so_that="I no longer have to order each one written down.",
)
written = Criterion(
    summary="A session in which the user corrects a convention ends with it written, or proposed for writing when no change was authorized.",
    of=capture,
    manual="Correct a convention in a session and read its diff or its last reply.",
)
no_home = Criterion(
    summary="Long-term knowledge with no stated home is recorded in the closest class, marked provisional, not asked about.",
    of=capture,
    manual="Read where a session put knowledge no document placed.",
)
environment = Story(
    summary="Facts of the machine found but not committed",
    of=upkeep,
    user=users.agent,
    situation=users.machine_fact,
    want="Facts about the machine and the deployment out of the repository yet routed from it, in one ignored file while few and as an index to detailed documents when many.",
    so_that="I know what a person would carry in their head, and the repository stays the project's own.",
)
routed_outside = Criterion(
    summary="A fresh session finds a deployment fact through the project's route without asking, and no machine fact is tracked in Git.",
    of=environment,
    manual="Ask a fresh session where the project is deployed, then search the tracked files for the host.",
)
self_applied = Story(
    summary="The skill follows itself",
    of=upkeep,
    user=users.user,
    situation=users.knowledge_change,
    want="This skill's own repository to follow the standards the skill sets.",
    so_that="The skill never contradicts itself by example.",
)
own_check = Criterion(
    summary="This repository's knowledge passes its own check.",
    of=self_applied,
    manual="Run `python3 -m knowledge check` in this repository.",
)

# --- Regaining control ----------------------------------------------------------------------------------------------

repair = Feature(
    summary="Regaining control of a project",
    serves=(product.maintainable,),
    excludes=("A detailed plan of the later slices: plans do not survive the changes they meet.",),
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

defects = Feature(summary="Handling a behaviour discrepancy", serves=(product.maintainable,))
fixed_at_cause = Story(
    summary="Fixed at the structure that allowed it",
    of=defects,
    user=users.user,
    situation=users.defect,
    want="A discrepancy traced to its cause and fixed in the structure that allowed it, not only made to disappear.",
    so_that="A fix that treats only the symptom does not leave the project a lasting hazard, as a session serving only its task would.",
)
cause_named = Criterion(
    summary="A defect report names the expected behaviour, the cause, and why the structure can no longer produce it.",
    of=fixed_at_cause,
    manual="Read the report of a defect fix.",
)

# --- Reporting ------------------------------------------------------------------------------------------------------

reports = Feature(summary="Reports that show loss of control as it happens", serves=(product.maintainable,))
debts_reported = Story(
    summary="Debt and knowledge problems in every report",
    of=reports,
    user=users.user,
    situation=users.reporting,
    want="Each report to name the debt and knowledge problems the change introduced or found, besides its scope and open risks.",
    so_that="I see the project losing control while it happens, not after.",
)
never_none = Criterion(
    summary="A report lists the debt its change introduced and never claims there was none.",
    of=debts_reported,
    manual="Read a session's report.",
)

# --- Shared operations ----------------------------------------------------------------------------------------------

operations = Feature(summary="Operations that reach beyond the session", serves=(product.maintainable,))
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
    want="An irreversible operation backed up, checked against a named invariant, and published only after the result is verified.",
    so_that="A mistake cannot destroy work or production state without a verified way back.",
)
backup_and_invariant = Criterion(
    summary="An irreversible operation records its verified backup, its before-and-after invariant comparison, and what stayed out of reach.",
    of=reversible_before_run,
    manual="Read the report of a history rewrite, data migration, or production change.",
)
