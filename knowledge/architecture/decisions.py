from .._meta import Decision
from ..requirements import facts, product, users
from ..requirements.features import engineering, governance, knowledge_system
from . import constraints

F = "meta/fixtures/"

language_objects = Decision(
    summary="Knowledge is objects in the project's own language, so the language checks references and required fields.",
    because=(
        knowledge_system.all_objects,
        knowledge_system.connected,
        users.code_not_prose,
        facts.modules_differ,
        constraints.standard_library_only,
    ),
    options=(
        "Declarations in front matter and comments, parsed by the tool",
        "One mechanism linking objects to code for every project",
    ),
    tests=(
        F + "import-error/expected/briefing.txt",
        F + "import-error/expected/check.txt",
    ),
)

one_sentence = Decision(
    summary="Each string an object holds is one sentence of at most 240 characters, and a list of points is a tuple of such strings.",
    because=(knowledge_system.one_sentence, users.code_not_prose, facts.postponed),
    options=(
        "A warning while a project migrates",
        "Prose attributes for what structure cannot say",
    ),
)

files_for_readers_without_commands = Decision(
    summary="Only a file that a framework loads by its path or a person reads is rendered, and agents read every guide through `guide <name>`.",
    because=(knowledge_system.by_command, governance.public),
    options=(
        "Render every guide to tracked Markdown, so agents in other projects read it as a file",
    ),
    text=(
        "A rendered file beside the objects is a second copy that someone edits, and an agent anywhere can run a command in the skill's directory.",
    ),
    tests=(F + "guides/expected/briefing.txt", F + "guides/expected/render.txt"),
)

# --- The meta-code's design -----------------------------------------------------------------------------------------

fixtures_define = Decision(
    summary="The fixtures' expected output defines the meta-code's behaviour, so a change starts with a fixture and every language's copy must print it byte for byte.",
    because=(knowledge_system.own_language,),
    options=("A specification in prose that each copy follows",),
    text=(
        "Output is deterministic for it: objects in name order, with no timestamps and no absolute paths.",
        "Each project prints its own `Project.command` (`python -m knowledge` or `node knowledge/main.ts`), while `meta/test` compares against one shared `expected/` baseline and uses `expected.<lang>/` only for native import errors.",
    ),
)
identity_is_binding = Decision(
    summary="An object's name is the module-level name it is bound to in the package, and one bound to no name or to two fails the check.",
    because=(knowledge_system.all_objects,),
    options=("An id field written in each object",),
    text=(
        "An id beside the variable is a second identity that drifts from it, and the editor's rename does not reach it.",
    ),
    tests=(F + "clean/expected/no-object.txt",),
)
walked_references = Decision(
    summary="References are found by walking every attribute, through tuples, lists, dicts and elements, so nothing declares them a second time.",
    because=(knowledge_system.all_objects,),
    options=("A field listing each object's references",),
    tests=(F + "clean/expected/dependents.txt", F + "clean/expected/chain.txt"),
)
lazy_references = Decision(
    summary="A reference to an object defined later is a lambda resolved after every module loads, and one that does not resolve fails the check.",
    because=(knowledge_system.all_objects,),
    options=(
        "Moving every object two guides share into one module, to break the import cycle",
    ),
    tests=(F + "guides/expected/check.txt",),
)
code_in_its_language = Decision(
    summary="A guide or rendered page states a block of code in its own language as a `Code` element holding the language and the lines, rendered as one fenced block.",
    because=(knowledge_system.all_objects, facts.context_cost),
    options=(
        "Writing code samples as `Command` lines, whose fence is always bash",
        "Keeping code samples only in hand-written documents",
    ),
    text=(
        "A page a person reads holds examples in the language they will write, such as Python nodes or YAML specs, and a block fenced as bash is not what the reader copies.",
    ),
    tests=(F + "guides/expected/guide.txt", F + "guides/expected/check.txt"),
)
elements_are_values = Decision(
    summary="Elements are values inside an object's field, with no name, reached through the object that holds them.",
    because=(knowledge_system.all_objects, facts.context_cost),
    options=("Every point of a guide as a named object",),
    text=(
        "Naming every point would multiply names nobody references and every query would list them.",
    ),
    tests=(F + "guides/expected/list-section.txt",),
)
token_estimate = Decision(
    summary="Tokens are estimated as UTF-8 bytes divided by 4, rounded up, so every language's copy reports the same size.",
    because=(knowledge_system.measured, fixtures_define),
    options=("A real tokenizer",),
    text=(
        "A tokenizer is not in either standard library and differs from model to model.",
    ),
)
rollup = Decision(
    summary="A dependency between parts of different wholes must be repeated by the parts just below their nearest common whole, so each level's picture is the roll-up of the level below.",
    because=(knowledge_system.one_command,),
    options=("Dependencies declared only at the level a writer happens to know",),
    tests=(
        F + "clean/expected/area-web.txt",
        F + "clean/expected/area-cart.txt",
        F + "clean/expected/area-store.txt",
    ),
)
home_area = Decision(
    summary="An object belongs to the area of the module owning the file it is defined in, unless that module owns the knowledge package itself.",
    because=(knowledge_system.mapped,),
    options=(
        "Areas by references alone, which left a guide's sections in the whole system",
    ),
    tests=(F + "clean/expected/area-system.txt", F + "guides/expected/area-system.txt"),
)
derived_status = Decision(
    summary="Whether a criterion is met is derived from the tests it names and never stored.",
    because=(knowledge_system.needs_below,),
    options=("A passed status recorded on each criterion or test case",),
    text=(
        "A stored status is runtime state that is false a month later, while a derived one is recomputed on every run.",
    ),
    tests=(
        F + "clean/expected/requirements.txt",
        F + "clean/expected/requirements-leaving.txt",
        F + "clean/expected/requirements-not.txt",
    ),
)
warnings_listed = Decision(
    summary="Every warning is listed on its own line in every briefing, while failures are only counted.",
    because=(knowledge_system.inferred_warned, facts.postponed),
    options=("Warnings counted like failures, with the details left to `check`",),
    tests=(F + "migrating/expected/check.txt",),
)
commands_beside_code = Decision(
    summary="Each command's usage and one-sentence description are registered beside its code, and `help` prints them.",
    because=(knowledge_system.all_objects,),
    options=("A table of commands in the guide",),
    text=("A table beside the code is a copy that a change to a command forgets.",),
    tests=(F + "clean/expected/help.txt", F + "clean/expected/unknown.txt"),
)
plain_overwrite = Decision(
    summary="Updating a project's meta-code is a plain overwrite, because the project's own classes and settings live in its own files.",
    because=(knowledge_system.updated,),
    options=("A copy each project patches",),
    text=("A patched copy drifts from every other project and from the fixtures.",),
)
tests_on_claims_only = Decision(
    summary="Only verifiable claim classes (criterion, quality, constraint, scenario, concept, decision and rule) carry `tests`, never modules.",
    because=(engineering.admitted, engineering.anchored_tests),
    options=(
        "Allowing `Module` to hold `tests`",
        "Creating a separate architecture object for each internal helper function's unit tests",
    ),
    text=(
        "A module is a structural noun rather than a claim, so `Module.tests` becomes a catch-all drawer that defeats anti-bloat.",
        "Tests for internal helpers belong on the boundary or on the claim the helper serves, so retiring the claim retires them too.",
    ),
    tests=(F + "clean/expected/types.txt", F + "broken/expected/check.txt"),
)
lightweight_test_guard = Decision(
    summary="Orphan and fake test paths are checked by a lightweight rule over declared globs with optional `unmigrated` prefixes, rather than parsing runner configs or scanning the whole tree.",
    because=(
        engineering.orphan_tests_fail,
        engineering.legacy_tests_warned,
        product.fast_gate,
    ),
    options=(
        "Scanning the whole repository or parsing test-runner configuration to catch hidden tests outside the test directory",
    ),
    text=(
        "Agents follow the declared test layout and fail by forgetting to anchor or retire tests, not by hiding them, so heavy defensive scanning would slow the gate without matching the real risk.",
    ),
    tests=(F + "broken/expected/check.txt", F + "migrating/expected/check.txt"),
)
object_warnings = Decision(
    summary="Objects emit warnings through `warn()`, keeping `check()` for blocking failures and aggregating rule warnings so briefings stay within budget.",
    because=(knowledge_system.extensible_warnings, knowledge_system.measured),
    options=(
        "Adding severity levels to `check()` return values",
        "Listing every oversized file on its own briefing line",
    ),
    text=(
        "Keeping `check()` as a list of failure strings preserves compatibility with existing projects, while aggregating per rule stops a large legacy tree from blowing the token budget.",
    ),
    tests=(F + "limits/expected/briefing.txt", F + "limits/expected/check.txt"),
)
reasoned_whitelist = Decision(
    summary="File and directory limit whitelists accept only `Decision` (silent) or `Debt` (warned) objects over `git ls-files` paths, and fail when stale.",
    because=(
        engineering.reasoned_whitelist,
        governance.reasons,
        lightweight_test_guard,
    ),
    options=(
        "Free-text reason strings in the whitelist",
        "Hard-coded directory ignore lists instead of `.gitignore` via `git ls-files`",
    ),
    text=(
        "A free-text string lets an agent self-exempt with a trivial diff, whereas a `Decision` or `Debt` carries checked premises and leaves automatically when the whitelist entry is retired.",
    ),
    tests=(F + "limits/expected/briefing.txt", F + "limits/expected/check.txt"),
)
size_ratchet = Decision(
    summary="In `FileLineLimit` a `Decision` excuses a file bare, while a `Debt` is `Oversize(debt, lines)` and holds it at exactly that count.",
    because=(engineering.file_lines_ratcheted, reasoned_whitelist),
    options=(
        "A Debt entry that excuses a file from any limit",
        "A recorded count on every entry, which freezes a file whose size is right",
        "A second mapping from the same paths to their counts",
        "A recorded count used as a ceiling, leaving a shrunk file room to grow back",
    ),
    text=(
        "A Debt says the size is wrong and carried, and without a count one such file went from 630 to 1448 lines in 18 days.",
    ),
)
layered_meta = Decision(
    summary="Each language's meta-code is a `_meta/` package of layers, where a file imports only its own layer or one its module depends on.",
    because=(
        engineering.file_lines_guarded,
        plain_overwrite,
        constraints.standard_library_only,
    ),
    options=(
        "One file per language, which grew past four times the project's own line limit and let object classes read the runner's globals",
        "A package split by moving text alone, which keeps the upward dependencies that make a small change load the whole engine",
    ),
    text=(
        "Both languages use the same layers, and the same file name wherever both need the file, so a change finds its twin without a search.",
        "`meta/update` replaces a project's `_meta/` directory whole, so a renamed or removed file leaves nothing behind.",
        "The package needs no build step: Python imports it as a package, and Node runs `_meta/index.ts` by type stripping.",
    ),
)
one_ambient_run = Decision(
    summary="The loaded graph, the project's settings and the per-run caches live in one lowest-layer `core/runtime` file that loading and evaluating set.",
    because=(layered_meta,),
    options=(
        "Passing a context to every `check()` and `warn()`, which every project class would accept although a process runs one package",
        "Module globals beside the runner, which made object classes depend upward on it",
    ),
)
behaviour_on_the_class = Decision(
    summary="A class renders, shows and cites its own instances, so a new element or class is added in one place.",
    because=(layered_meta,),
    options=(
        "Central renderer and inspector functions that branch on `isinstance`, which every new element must edit in several places",
    ),
)
public_surface = Decision(
    summary="A project imports only from `_meta`, which exports what its classes, rules and custom commands use and nothing else, without underscores.",
    because=(knowledge_system.extensible_warnings, layered_meta),
    options=(
        "Projects importing underscore names or inner files, which turns every internal rename into a break in their code",
        "Exporting the element base and the inspectors too, which makes each a promise no project has asked for",
    ),
    text=(
        "Both languages export the same set, and TypeScript adds only what its own knowledge needs: `field`, types and file helpers.",
        "An internal name is exported when a project's class, rule or command needs it.",
    ),
)
erasable_typescript_schema = Decision(
    summary="The TypeScript meta-code runs directly on Node type stripping via explicit `field()` schemas on `.with()`, V8 call-site binding capture, and `process.getBuiltinModule` without `@types/node`.",
    because=(
        knowledge_system.typescript,
        constraints.standard_library_only,
        language_objects,
        identity_is_binding,
    ),
    options=(
        "A Python-to-TypeScript transpiler or shared code generator, which costs more than maintaining two copies tested against the same fixtures",
        "Plain TypeScript subclass fields without `.with()`, which disappear under type stripping and leave `types` and runtime checks blind",
        "Top-level `node:*` imports, which fail `tsc` in frontend projects or repositories without `@types/node`",
    ),
    tests=(F + "clean/expected/types.txt", F + "broken/expected/check.txt"),
)
agent_as_intermediary = Decision(
    summary="Model AI agent roles as `Agent(Need)` with `acts_for` and non-exclusive `user`/`agent` fields on `Story` and `Circumstance`, rather than flattening agents into `User`.",
    because=(knowledge_system.intermediary_agents, users.agents_operate),
    options=(
        "Treating agent roles as flat `User` objects without delegation links",
        "Keeping only `Story.user` with an optional `via` tag",
    ),
    text=(
        "Flattening agents into `User` loses who owns the goal and where agent authority stops, while a passive `via` tag hides that agents directly call CLIs, APIs, and probes.",
        "Non-exclusive `user` and `agent` fields let one `Story` serve a user directly, an agent intermediary, or both across shared interfaces.",
    ),
    tests=(F + "clean/expected/requirements.txt", F + "broken/expected/check.txt"),
)
builders_are_qualities_not_roles = Decision(
    summary="Whoever builds or maintains the product is never a `User`, `Agent` or `Actor`; their needs are qualities and constraints, and their moments are `Situation`s.",
    because=(knowledge_system.builders_are_no_user, users.stuffs_arc42),
    options=(
        "A maintainer or developer role among the users, which the briefing would then print as a user of the product",
        "A warning on words such as maintainer in a user's summary, which a synonym avoids and which fires on honest uses",
    ),
    text=(
        "Building and maintaining the product is how it is made, so the people and agents who do it sit inside its development and not across its boundary.",
        "Their need enters as a `Quality` with a measurable target such as maintainability, and the way the work is done as a `Constraint`.",
        "A guide for work on the project itself hangs on a `Situation` that names the moment, with no role behind it, as this skill's own guides do.",
    ),
    tests=(F + "clean/expected/types.txt::never someone who builds or maintains it",),
)
document_warns_until_its_reason_is_its_own = Decision(
    summary="A `Document` warns until a `Decision` that only it rests on says why it stays hand-written, and an entry file is a `Page`, not a `Document`.",
    because=(
        knowledge_system.document_reason_is_its_own,
        knowledge_system.unregistered_docs_fail,
    ),
    options=(
        "Accepting one shared `Decision` such as 'readers and tools open Markdown' for every document",
        "A new class for entry files, since `Page` already renders `AGENTS.md`, `SKILL.md` and `README.md` from objects",
        "Failing the check instead of warning, which would break every existing project at once",
    ),
    text=(
        "A reason that holds for any Markdown file excuses none, so a registered file is a standing exception until its own reason is written.",
        "The warning counts a `Decision` shared with another `Document` as no reason, and a project then writes one per document or turns the prose into objects.",
    ),
    tests=(F + "guides/expected/check.txt::hand-written prose whose reason",),
)
a_reason_is_one_dimension = Decision(
    summary="A reason is one dimension: naming a need that is refined into parts fails, and a reason named by more than `Project.reason_limit` objects warns, whatever its class.",
    because=(
        knowledge_system.reason_carried_by_many_warns,
        knowledge_system.refined_need_is_named_by_part,
        knowledge_system.all_objects,
    ),
    options=(
        "Failing the count, which whether a reason is several dimensions is a judgment and a project can answer by moving dependents around",
        "Warning only for a Constraint, Concept or Decision, which left out the goals and qualities, the most cited reasons of the first project measured",
        "Counting every relation that rests on, which made a module with many known gaps look like a catch-all",
        "Grouping the dependents by the other reasons they name, which cannot tell a narrower reason from a peer need",
        "Checking the reason's wording, such as a banned word, which a catch-all avoids by choosing another",
        "Failing an object that names a reason and another reason that rests on it, which reads `because` as inherited when it also says what the object builds on: a rule serves the hook's speed and builds on the cache that serves it too",
    ),
    text=(
        "A reason many objects cite is easy to write and satisfies every `because`, yet it excuses none of them.",
        "The count is of the objects that name it in their reason field, and a project turns the warning off with `reason_limit=None`.",
        "Only a refinement is certain to be redundant, because a part says all of what the whole would say of it; a decision or constraint between two reasons says something more.",
        "A quality refines a goal or another quality, each part with a measurable target of its own, and an object then names the part: the split is what the check holds in place.",
    ),
    tests=(
        F + "reasons/expected/check.txt::probably several dimensions",
        F + "reasons/expected/check.txt::name the part it rests on",
    ),
)
a_class_may_give_its_instances_reason = Decision(
    summary="A class sets `class_reason`, one sentence saying why every instance exists, and an instance of it needs no `because`.",
    because=(
        knowledge_system.class_gives_the_reason,
        knowledge_system.reason_carried_by_many_warns,
    ),
    options=(
        "Every project writing one reason object for each rule the skill ships, which becomes a catch-all that fails to say anything",
        "A reason object inside the skill that projects reference, which the copied meta-code cannot carry",
        "Dropping the reason requirement for the skill's rules, which would let a project's own rule go unexplained as well",
    ),
    text=(
        "The skill owns what its rule classes check, so it also owns why, and a project writes a reason only for what is its own.",
        "A project's own rule class sets `class_reason` the same way, and an instance can still add a `because` for a reason of its own.",
    ),
    tests=(
        F + "limits/expected/check.txt::dir_entries",
        F + "broken/expected/check.txt::faults.bare",
    ),
)
default_document_guard = Decision(
    summary="Every tracked or unignored Markdown file outside `Generated` fails unless covered by a `Document` or `EveryFileIsDocument` whitelist entry backed by a `Decision` or `Debt`.",
    because=(
        knowledge_system.unregistered_docs_fail,
        knowledge_system.evidence_covers_its_files,
        knowledge_system.all_objects,
        reasoned_whitelist,
    ),
    options=(
        "Requiring every project to instantiate EveryFileIsDocument manually",
        "Hardcoding filename exemptions such as AGENTS.md and README.md",
        "Allowing unreasoned `Document` entries or bare `exclude` globs",
    ),
    text=(
        "Leaving the guard opt-in or letting `Document` and `exclude` skip reasons lets unobjectified prose accumulate silently.",
        "Every surviving hand-written Markdown file requires either a `Decision` proving why it stays a human/external manual or a `Debt` keeping it visible until retired.",
    ),
    tests=(
        F + "broken/expected/check.txt::no Document or Generated names them",
        F + "broken/expected/check.txt::requires a Decision or Debt in `because`",
        F + "limits/expected/briefing.txt::Debt-whitelisted document",
        F + "limits/expected/check.txt::whitelist for docs/bad.md",
    ),
)
unknown_reason_element = Decision(
    summary="An explicit `Unknown(note)` element satisfies `because` on reasoned objects while warning in every briefing, instead of failing the gate or creating a placeholder premise object.",
    because=(
        knowledge_system.unknown_reason_warns,
        governance.reasons,
        facts.postponed,
    ),
    options=(
        "Leaving missing reasons to fail `check`, which pressures agents into inventing fake premises or attaching broad goals",
        "Creating a separate `Premise(provisional=True)` object per unknown reason, which mislabels unknown as agent-inferred and risks leftover objects",
        "Accepting plain strings or empty `because`, which lets missing reasons pass silently without deliberate marking",
    ),
    text=(
        "A known gap is a warning, never silence, and failing the gate teaches agents to hide it behind fabricated reasons.",
        "Making `Unknown` an element inside `because` binds it to its owner so deleting the object removes it, checks its note as one sentence, and rejects it on `when`.",
    ),
    tests=(
        F + "reasons/expected/briefing.txt",
        F + "reasons/expected/check.txt",
    ),
)
record_before_acting_only = Decision(
    summary="Durable needs, decisions, preferences and governance rules from a conversation are written into requirements, architecture and governance objects when an authorized change begins, never during unacted discussion.",
    because=(
        governance.written,
        engineering.objects_first,
        product.over_recorded,
    ),
    options=(
        "Auto-writing preferences into objects or a staging inbox during discussion, which commits unformed ideas and breaks strict graph checks",
        "Ending every unacted discussion with a proposed-writes list asking the user to approve recording, which taxes the user's attention",
    ),
    text=(
        "Recording before code turns writing requirements into an understanding check: conflicts or missing motivation stop the agent with concrete options before code is touched.",
        "Unacted discussion stays out of the repository because decisions not yet put to work are cheap to drop and expensive to tidy.",
    ),
)
binding_and_show = Decision(
    summary="Separate edit-time constraints (`binding()`, `where`) from full inspection (`show <name>`), gate ancestor inheritance with `cascades`, and warn on `where_budget` in `check` and the briefing.",
    because=(
        knowledge_system.object_inspection,
        knowledge_system.where_measured,
        facts.context_cost,
    ),
    options=(
        "One hook for both `where` and `show`, skipping `Debt` as a special case, which leaves a misleading name that invites other subclasses to dump full records into `where`",
        "A free-form hook for `show` alongside a second hook for `where`, which duplicates field declarations that `show` already reflects automatically and silently hides migrated overrides from `where`",
        "Checking `where_budget` only on demand during `where` calls, which left oversized modules invisible in `check` and the briefing",
    ),
    text=(
        "`show <name>` prints every non-empty field and relation by reflection so subclasses write no display boilerplate.",
        "`Debt` and `Evidence` set `cascades = False` so ancestor costs and measurements stay on their own module instead of repeating across every child's `where` output.",
    ),
    tests=(
        F + "clean/expected/show.txt",
        F + "clean/expected/where-roomy.txt",
        F + "limits/expected/check.txt",
        F + "broken/expected/check.txt",
    ),
)
three_pillar_governance = Decision(
    summary="Separate repository governance into a third pillar with `Placement`, built-in `EveryPathHasPart`, a `governance` command, and `GovernanceKind` completeness checks instead of mixing it into architecture.",
    because=(
        knowledge_system.placement_checked,
        knowledge_system.governance_complete,
        knowledge_system.every_path_guarded,
        facts.context_cost,
    ),
    options=(
        "Keeping standards, rules and layout conventions under `architecture/` with guidance edits only, which leaves repo norms invisible to completeness checks and buried in `(whole system)`",
        "Putting every file placement rule into `Standard`, which prints all layout details in every briefing and exhausts the first-layer token budget",
        "Checking governance completeness only with a warning, which lets projects skip layout or knowledge-maintenance rules indefinitely",
    ),
    text=(
        "Governance sits above architecture in the dependency graph: it may reference requirements and architecture modules, while neither requirements nor architecture rest on governance.",
        "`Placement` states where kinds of files belong and checks its base path without inflating the briefing, while `governance [kind]` prints standards, placements, rules and managed files on demand.",
        "Requiring `GovernanceKind` coverage (`layout`, `workflow`, `knowledge`) mirrors arc42 chapters for architecture so no project omits how its repository and knowledge system are maintained.",
    ),
    tests=(
        F + "clean/expected/governance.txt",
        F + "broken/expected/check.txt",
        F + "limits/expected/check.txt",
    ),
)
