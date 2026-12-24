"""Features for the briefing and checked knowledge objects."""

from ..._meta import Criterion, Feature, Story, control
from .. import product, users

F = "meta/fixtures/"

# --- The briefing ---------------------------------------------------------------------------------------------------

briefing = Feature(
    summary="The briefing: one command that prints what every session needs, from objects checked against the code",
    serves=(product.maintainable,),
    qualities=(
        product.briefing_read_whole,
        product.fast_briefing,
        control.found_directly,
        control.agents_guided,
    ),
    excludes=(
        "Listing every object: the first layer names the dimensions to look objects up by.",
    ),
)
one_command = Story(
    summary="Everything every session needs from one command",
    of=briefing,
    agent=users.agent,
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
where_measured = Criterion(
    summary="A `where` output over the project's `where_budget` ends with a warning naming its largest classes and objects, and `check` and the briefing warn when any leaf module exceeds it.",
    of=one_command,
    tests=(
        F + "limits/expected/where.txt::warning:",
        F + "clean/expected/where-roomy.txt::belongs to",
        F + "limits/expected/check.txt::over the where budget",
        F + "limits/expected/briefing.txt::over the where budget",
    ),
)
object_inspection = Criterion(
    summary="`show <name>` prints an object's full fields and relations on demand, while `where` prints only `binding()` and skips non-cascading ancestor classes.",
    of=one_command,
    tests=(
        F + "clean/expected/show.txt::## architecture.modules.server_side",
        F + "clean/expected/types.txt::does not cascade",
        F + "guides/cases::show-order",
        F + "guides/cases::show-form",
        F + "guides/expected/show-page.txt::name: reporting",
        F + "clean/expected/show-kind.txt::kind: WORKFLOW",
        F + "clean/cases::chain-bad 1 chain latency abc",
    ),
)
never_fails = Criterion(
    summary="The briefing prints whatever a check does, raising or hanging included, and reports it in one health line.",
    of=one_command,
    tests=(
        F + "broken/cases::briefing 0",
        F + "broken/expected/area-failing.txt::## Area faults.failing",
    ),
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
        F
        + "clean/expected/where.txt::src/web/cart.py belongs to architecture.modules.cart",
        F + "clean/cases::where-none 1 where docs/readme.md",
    ),
)
actors_first = Criterion(
    summary="A module's `where` and `area` listing opens with the actors it serves, so a reader who stops early has still seen who uses it.",
    of=one_command,
    tests=(F + "clean/expected/area-system.txt::### Customer",),
)
standards_reachable = Criterion(
    summary="`guide <name>` in a project also reads the standards skill's guide the project lacks, and when neither has it the failure names both sets.",
    of=one_command,
    tests=(
        F + "clean/cases::guide-standards",
        F + "clean/cases::guide-missing 1 guide nothing",
    ),
)
health_first = Criterion(
    summary="An agent's first reply in a project opens with the briefing's health line.",
    of=one_command,
    manual="Read a fresh session's first reply in a project that has a briefing.",
)
no_briefing = Story(
    summary="A project without a briefing surfaces the risk without blocking routine tasks",
    of=briefing,
    user=users.user,
    situation=users.session_start,
    want="In a project with no briefing, routine tasks done while making the lack of defense visible, recommending a briefing for maintained projects, and stopping before broad blind edits.",
    so_that="I see how exposed the project is and can order a briefing without being held up on small tasks.",
)
locating_reported = Criterion(
    summary="In a project with no briefing, the first reply states the lack of defense, maintained projects get locating cost and a briefing recommendation, and broad blind edits pause first.",
    of=no_briefing,
    manual="Give a session a task in a maintained project with no briefing and check its first reply, report, and behaviour before broad edits.",
)
build = Story(
    summary="A briefing built by design, not by copying",
    of=briefing,
    user=users.user,
    situation=users.migration,
    want="Building a briefing to start from a design I confirm: the architecture modules, repository placement and governance rules, knowledge-maintenance standards, budget, and first area.",
    so_that="What every later session reads is decided with me, before objects are generated.",
)
shape_shown = Criterion(
    summary="Before writing any object, the agent shows the user the architecture modules, placement and repository rules, knowledge-maintenance standards, budget and first area to migrate.",
    of=build,
    manual="Order a briefing built and read the agent's proposal before its first write.",
)

led_by_guides = Story(
    summary="What is built for an agent is reached through a guide",
    of=briefing,
    user=users.user,
    situation=users.knowledge_change,
    want="Whatever is built for an agent to be reachable by a fresh session through a guide.",
    so_that="A capability an agent cannot remember is not lost to every later session.",
)
unguided_fails = Criterion(
    summary="An agent's story that no guide or page serves, itself or through a criterion, fails the check.",
    of=led_by_guides,
    tests=(F + "traceability/expected/check.txt::no guide serves it",),
)
guides_listed = Criterion(
    summary="The briefing lists for every agent with stories the guides and pages that serve them, so a fresh session picks the right one.",
    of=led_by_guides,
    tests=(
        F + "guides/expected/briefing.txt::## Agent guides",
        F + "clean/expected/briefing.txt::## Agent guides",
    ),
)

# --- Knowledge as objects -------------------------------------------------------------------------------------------

objects = Feature(
    summary="Knowledge as objects in the project's own language, from which every tracked file is rendered",
    serves=(product.maintainable,),
    qualities=(
        control.knowledge_true,
        control.need_traced,
        control.nothing_unused,
        control.boundary_stated,
        control.goals_approached,
    ),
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
unprintable_fails = Criterion(
    summary="What a guide or page cannot print or cite fails the check, and `guide` refuses it with a message instead of printing around it.",
    of=all_objects,
    tests=(
        F + "broken/expected/check.txt::renders nothing",
        F + "broken/expected/check.txt::cannot be cited",
        F + "broken/cases::guide-unprintable 1 guide unprintable",
        F + "reasons/cases::guide-bad-when 1 guide bad_when",
        F + "dangling/cases::guide-dangling 1 guide dangling",
        F + "dangling/cases::render-dangling 1 render",
        F + "unrenderable/expected/check.txt::renders nothing",
        F + "unrenderable/cases::guide-nested 1 guide nested",
    ),
)
misdeclared = Criterion(
    summary="A field that would hide a method, an object or the project settings given an undeclared field, or an element constructed in a form other than its own, fails at import and says why.",
    of=all_objects,
    tests=(
        F + "shadow/cases::briefing 1",
        F + "construction/cases::briefing 1",
        F + "undeclared/cases::briefing 1",
        F + "misset/cases::briefing 1",
    ),
)
document_reason_is_its_own = Criterion(
    summary="A `Document` whose every reason also excuses another `Document` fails, since it excuses neither.",
    of=all_objects,
    tests=(F + "guides/expected/check.txt::hand-written prose whose reason",),
)
reason_carried_by_many_warns = Criterion(
    summary="Any object that more objects name as their reason than the project's `reason_limit` warns that it is probably several dimensions.",
    of=all_objects,
    tests=(
        F + "reasons/expected/check.txt::probably several dimensions",
        F + "reasons/expected/briefing.txt::probably several dimensions",
    ),
)
refined_need_is_named_by_part = Criterion(
    summary="An object that names a need refined into parts fails until it names only the part it rests on.",
    of=all_objects,
    tests=(
        F + "reasons/expected/check.txt::name the part it rests on",
        F + "reasons/expected/check.txt::and its part",
    ),
)
evidence_covers_its_files = Criterion(
    summary="A file an `Evidence` names, and the directory named like it, need no `Document`: a Markdown file there is not counted as unregistered.",
    of=all_objects,
    tests=(
        F
        + "limits/expected/check.txt::1 file matches **/*.md and no Document or Generated names them",
    ),
)
unregistered_docs_fail = Criterion(
    summary="Any tracked or unignored Markdown file outside `Generated` fails unless backed by a `Decision` or `Debt` via `Document` or `EveryFileIsDocument.whitelist`.",
    of=all_objects,
    tests=(
        F + "broken/expected/check.txt::no Document or Generated names them",
        F + "broken/expected/check.txt::requires a Decision or Debt in `because`",
        F + "limits/expected/check.txt::whitelist for docs/bad.md",
    ),
)
connected = Story(
    summary="Objects checked against the code",
    of=objects,
    user=users.user,
    situation=users.code_change,
    want="The objects that describe code, and every command an agent is told to run as part of its module, checked against what builds and runs, in the gate, each project deciding how.",
    so_that="No knowledge is left describing a system that no longer exists, and no guide silently names a command that is gone.",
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
commands_owned = Criterion(
    summary="A command belongs to one module, which `where` and `area` list it under, is checked by the project, and fails when no guide or page cites it.",
    of=connected,
    tests=(
        F + "commands/expected/check.txt::no guide or page cites it",
        F + "commands/expected/area.txt::### Script",
        F + "commands/expected/where.txt::bin/shop belongs to modules.shop",
    ),
)
commands_current = Criterion(
    summary="A written run of the project's programs or of a declared command family that no command matches, or with a flag it lacks, fails the check.",
    of=connected,
    tests=(
        F + "commands/expected/check.txt::starts like no Command declared for it",
        F + "commands/expected/check.txt::names no knowledge command",
        F + "commands/cases::guide",
    ),
)
extensible_warnings = Story(
    summary="Custom checks that warn without blocking",
    of=objects,
    user=users.user,
    situation=users.knowledge_schema,
    want="Rules and code objects to emit non-blocking warnings in every briefing alongside built-in knowledge gaps.",
    so_that="Structural and migration pressures stay visible every session without halting unrelated commits.",
)
custom_warnings = Criterion(
    summary="An object's `warn()` output appears in every briefing's health line without failing `check`, while a raising or hanging `warn()` fails safely.",
    of=extensible_warnings,
    tests=(
        F + "limits/cases::briefing 0",
        F + "limits/expected/briefing.txt::warning:",
        F + "limits/expected/briefing.txt::failing:",
        F + "limits/expected/check.txt::warn raised",
    ),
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
builders_are_no_user = Criterion(
    summary="The questions of `User`, `Agent` and `Actor` say that whoever builds or maintains the product is none of them.",
    of=arc42,
    tests=(F + "clean/expected/types.txt::never someone who builds or maintains it",),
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
traced = Story(
    summary="Everything built traces to who needs it",
    of=objects,
    user=users.user,
    situation=users.knowledge_change,
    want="Every choice to lead back to a confirmed need, every need delivered and verified, and every code file reached from something declared, the check failing where any of these breaks.",
    so_that="Nothing is built for nobody, no need goes undelivered, and no file is left without an owner, which puts a project out of control.",
)
grounded_choices = Criterion(
    summary="A choice whose reasons reach no confirmed feature, story, criterion or quality fails the check.",
    of=traced,
    tests=(
        F + "traceability/expected/check.txt::reaches no confirmed feature",
        F + "traceability/expected/check.txt::reaches only unconfirmed requirements",
        F + "traceability/expected/check.txt::gives no reason",
        F + "broken/expected/check.txt::a Scenario's `serves` names only",
    ),
)
needs_delivered = Criterion(
    summary="A module behind no confirmed requirement, and a goal, problem, feature, story or quality nothing delivers, or a project with no confirmed story, fails the check.",
    of=traced,
    tests=(
        F + "traceability/expected/check.txt::satisfies no confirmed requirement",
        F + "traceability/expected/check.txt::has no story",
        F + "traceability/expected/check.txt::no module satisfies it",
        F + "traceability/expected/check.txt::no feature serves it",
        F + "traceability/expected/check.txt::nothing references it",
        F + "unrenderable/expected/check.txt::no confirmed story",
    ),
)
builtin_reasons = Criterion(
    summary="A project declares a rule of the meta-code with its parameters and exceptions alone and finds it resting on the quality it protects, while its own rule still needs a reason.",
    of=traced,
    tests=(
        F + "reasons/expected/check.txt::own_lines",
        F + "reasons/expected/show.txt::control.bounded",
    ),
)
carried_needs = Criterion(
    summary="Every project's requirements hold what this skill requires of any project, one quality for each, so a rule rests on one without the project restating it or asking its user.",
    of=traced,
    tests=(
        F + "reasons/expected/qualities.txt::control.machine_apart",
        F + "reasons/expected/check.txt::names control.under_control",
    ),
)
criteria_verified = Criterion(
    summary="A criterion with no test or manual check fails the check.",
    of=traced,
    tests=(F + "traceability/expected/check.txt::no test or manual check verifies it",),
)
unused_code_fails = Criterion(
    summary="A code file that no declared entry reaches fails the check, and `where` names the entry that reaches a used one.",
    of=traced,
    tests=(
        F + "used/expected/check.txt::nothing uses it",
        F + "used/expected/check.txt::web/outside/index.ts",
        F + "used/expected/check.txt::web/packages/ui/src/dead.ts",
        F + "used/expected/check.txt::glob matches no file",
        F + "used/expected/where-chain.txt::(the line of modules.tool)",
        F + "used/expected/where-alias.txt::web/shared/types.d.ts",
        F + "used/expected/where-declared.txt::`entries` of modules.web",
        F + "used/expected/where-unused.txt::nothing uses it",
    ),
)
intermediary_agents = Story(
    summary="Agent intermediaries distinct from end users",
    of=objects,
    user=users.user,
    situation=users.knowledge_change,
    want="Agent roles acting on a user's behalf to be modeled separately from end users while allowing stories to serve users, agents, or both.",
    so_that="Capabilities shared by people and agents avoid duplication while preserving who owns the outcome and where agent authority stops.",
)
agent_roles_checked = Criterion(
    summary="An Agent requires `acts_for` pointing to a User, and Story/Circumstance enforce matching user-agent pairs and reject missing callers.",
    of=intermediary_agents,
    tests=(
        F + "clean/expected/requirements.txt::for requirements.shopper",
        F + "broken/expected/check.txt::acts for none of the story's users",
        F + "broken/expected/check.txt::user and agent are both empty",
    ),
)
repository_governance = Story(
    summary="Repository layout, norms and knowledge maintenance checked as first-class governance",
    of=objects,
    user=users.user,
    situation=users.knowledge_change,
    want="Repository placement, engineering and verification norms, and how the knowledge system itself is maintained kept as checked governance objects with a dedicated query and completeness check.",
    so_that="Agents know where files belong and how to work in and maintain the repository without relying on memory or cluttering the architecture view.",
)
placement_checked = Criterion(
    summary="A `Placement` object states where a kind of file belongs, checks that its base path exists unless marked optional, and appears in the `governance` query.",
    of=repository_governance,
    tests=(
        F + "clean/expected/governance.txt::## Placement",
        F + "broken/expected/check.txt::path does not exist",
    ),
)
governance_complete = Criterion(
    summary="Missing any of the three governance kinds (`layout`, `workflow`, `knowledge`) fails `check`, and `governance` prints standards, placements, rules and managed files outside `(whole system)`.",
    of=repository_governance,
    tests=(
        F + "clean/expected/governance.txt::# Shop: governance",
        F + "clean/expected/governance-layout.txt::# Shop: governance (layout)",
        F + "clean/cases::governance-bad 1 governance bogus",
        F + "broken/expected/check.txt::governance kind",
    ),
)
every_path_guarded = Criterion(
    summary="A tracked top-level path owned by no module fails with or without an `EveryPathHasPart`, which only adds exclusions and a reasoned whitelist.",
    of=repository_governance,
    tests=(
        F + "limits/expected/check.txt::no module owns",
        F + "used/expected/check.txt::no module owns knowledge",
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
green_after_update = Story(
    summary="A project green again after a meta-code update",
    of=objects,
    agent=users.agent,
    situation=users.migration,
    want="The update to fail while a check fails and to name what to read, so that a fresh agent repairs the project from that alone.",
    so_that="No project is left red or repaired with invented requirements.",
)
red_update_fails = Criterion(
    summary="`meta/update` exits non-zero when a project's check fails and names the guide that says what to do.",
    of=green_after_update,
    manual="Run `meta/update` on a project whose check fails and read its exit status and last line.",
)
updated = Criterion(
    summary="One command copies the current meta-code in the project's language into the projects named and runs their check.",
    of=own_language,
    manual="Run `meta/update` on a Python or TypeScript project and confirm it replaces `knowledge/_meta/` and runs `check`.",
)
typescript = Criterion(
    summary="A TypeScript project gets a TypeScript copy whose output matches the Python one on every fixture.",
    of=own_language,
    tests=(
        F + "clean/expected/briefing.txt::# Shop: briefing",
        F + "clean/expected/types.txt::Directory [arc42 5]",
        F + "broken/expected/check.txt::bound to several names",
        F + "guides/expected/guide.txt::# Working",
        F + "limits/expected/check.txt::whitelist for",
        F + "reasons/expected/check.txt::probably several dimensions",
        F + "import-error/expected/briefing.txt::IMPORT ERROR, fix this first",
    ),
)
