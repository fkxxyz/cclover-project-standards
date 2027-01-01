"""Decisions on what knowledge objects are, how they are named, referenced and rendered."""

from ..._meta import Decision, Rejected, control
from ...requirements import facts
from ...requirements import product
from ...requirements import users
from ...requirements.features import governance
from ...requirements.features import knowledge_system
from .. import constraints
from .commands import layered_meta

F = "meta/fixtures/"

language_objects = Decision(
    summary="Knowledge is objects in the project's own language, so the language checks references and required fields.",
    because=(
        knowledge_system.misdeclared,
        users.code_not_prose,
        facts.modules_differ,
        constraints.standard_library_only,
    ),
    options=(
        Rejected(
            "Declarations in front matter and comments, parsed by the tool",
            why="A declaration in front matter or a comment is checked by no type checker, so a stale reference stays unnoticed.",
        ),
        Rejected(
            "One mechanism linking objects to code for every project",
            why="Projects differ in language and layout, so one linking mechanism would fit none of them.",
        ),
    ),
    why="In the project's own language the type checker holds every reference and required field, so a stale name fails before the gate runs.",
    tests=(
        F + "import-error/expected/briefing.txt",
        F + "import-error/expected/check.txt",
        F + "removed-name/expected/briefing.txt",
        F + "removed-name/expected/check.txt",
    ),
)

one_sentence = Decision(
    summary="Each string an object holds is one sentence of at most 240 characters, and a list of points is a tuple of such strings.",
    because=(knowledge_system.one_sentence, users.code_not_prose, facts.postponed),
    options=(
        Rejected(
            "A warning while a project migrates",
            why="A warning lets a padded statement wait as a warning while the migration never finishes.",
        ),
        Rejected(
            "Prose attributes for what structure cannot say",
            why="A prose attribute invites what structure can state to be written as prose instead.",
        ),
    ),
    why="A statement padded past one sentence buries what it says and is what a reader skips.",
)

files_for_readers_without_commands = Decision(
    summary="Only a file that a framework loads by its path or a person reads is rendered, and agents read every guide through `guide <name>`.",
    because=(knowledge_system.by_command, governance.front_page),
    options=(
        Rejected(
            "Render every guide to tracked Markdown, so agents in other projects read it as a file",
            why="A rendered file beside the objects is a second copy that someone edits, and an agent anywhere can run a command in the skill's directory.",
        ),
    ),
    why="A rendered copy beside the objects is a second place someone edits, while a command prints the guide from the one source.",
    text=(
        "A rendered file beside the objects is a second copy that someone edits, and an agent anywhere can run a command in the skill's directory.",
    ),
    tests=(F + "guides/expected/briefing.txt", F + "guides/expected/render.txt"),
)

fixtures_define = Decision(
    summary="The fixtures' expected output defines the meta-code's behaviour, so a change starts with a fixture and every language's copy must print it byte for byte.",
    because=(knowledge_system.typescript,),
    options=(
        Rejected(
            "A specification in prose that each copy follows",
            why="A prose specification is read by each copy's author, so the two copies drift apart without a fixture noticing.",
        ),
    ),
    why="Expected output is deterministic and byte for byte, so a copy that differs fails before it reaches a project.",
    text=(
        "Output is deterministic for it: objects in name order, with no timestamps and no absolute paths.",
        "Each project prints its own `Project.command` (`python -m knowledge` or `node knowledge/main.ts`), while `meta/test` compares against one shared `expected/` baseline and uses `expected.<lang>/` only for native import errors.",
    ),
)

identity_is_binding = Decision(
    summary="An object's name is the module-level name it is bound to in the package, and one bound to no name or to two fails the check.",
    because=(control.knowledge_true,),
    options=(
        Rejected(
            "An id field written in each object",
            why="An id beside the variable is a second identity that drifts from it, and the editor's rename does not reach it.",
        ),
    ),
    why="An id beside the variable is a second identity that drifts from it, and the editor's rename does not reach it.",
    text=(
        "An id beside the variable is a second identity that drifts from it, and the editor's rename does not reach it.",
    ),
    tests=(F + "clean/expected/no-object.txt",),
)

walked_references = Decision(
    summary="References are found by walking every attribute, through tuples, lists, dicts and elements, so nothing declares them a second time.",
    because=(control.knowledge_true,),
    options=(
        Rejected(
            "A field listing each object's references",
            why="A list of references beside the attributes is a second declaration that drifts from what the object holds.",
        ),
    ),
    why="Walking every attribute finds references through tuples, lists, dicts and elements, so nothing declares them a second time.",
    tests=(F + "clean/expected/dependents.txt", F + "clean/expected/chain.txt"),
)

lazy_references = Decision(
    summary="A reference to an object defined later is a lambda resolved after every module loads, and one that does not resolve fails the check.",
    because=(control.knowledge_true,),
    options=(
        Rejected(
            "Moving every object two guides share into one module, to break the import cycle",
            why="Moving shared objects into one module makes one file grow for every pair of guides that cites each other.",
        ),
    ),
    why="A lambda resolved after every module loads lets two guides cite each other without moving their objects together.",
    tests=(F + "guides/expected/check.txt",),
)

code_in_its_language = Decision(
    summary="A guide or rendered page states a block of code in its own language as a `Code` element holding the language and the lines, rendered as one fenced block.",
    because=(control.knowledge_true, facts.context_cost),
    options=(
        Rejected(
            "Writing code samples as command lines, whose fence is always bash",
            why="A block fenced as bash is not what the reader copies when the example is Python or YAML.",
        ),
        Rejected(
            "Keeping code samples only in hand-written documents",
            why="A hand-written document is a second place someone edits, and a page a person reads then has no examples.",
        ),
    ),
    why="A page a person reads holds examples in the language they will write, so what they copy is what the block says.",
    text=(
        "A page a person reads holds examples in the language they will write, such as Python nodes or YAML specs, and a block fenced as bash is not what the reader copies.",
    ),
    tests=(F + "guides/expected/guide.txt", F + "guides/expected/check.txt"),
)

elements_are_values = Decision(
    summary="Elements are values inside an object's field, with no name, reached through the object that holds them.",
    because=(control.knowledge_lean, facts.context_cost),
    options=(
        Rejected(
            "Every point of a guide as a named object",
            why="Naming every point multiplies names nobody references and every query would list them.",
        ),
    ),
    why="Naming every point would multiply names nobody references and every query would list them.",
    text=(
        "Naming every point would multiply names nobody references and every query would list them.",
    ),
    tests=(F + "guides/expected/list-section.txt",),
)

node_limit = Decision(
    summary="Every agent-facing node is measured in characters against a fixed limit of 6000 that bounds all a reader must take in at one moment, and an oversized node fails the check.",
    because=(knowledge_system.measured, fixtures_define),
    options=(
        Rejected(
            "A configurable token budget, which lets oversized views pass by raising it",
            why="A configurable budget lets an oversized view pass by raising it.",
        ),
        Rejected(
            "Folding a node that outgrows the limit, its rules to one line each or its lists to counts, so that it fits",
            why="Folding hides growth from the limit: content keeps arriving while the check stays green, and the reader still takes in all of it.",
        ),
    ),
    why="Characters make the limit independent of tokenizers and apply equally to each language's output.",
    text=(
        "Characters make the limit independent of tokenizers and apply equally to each language's output.",
        "Every view is one node of a tree, its own conclusion and one line per child that opens in turn, so a node holds nothing that splitting the project's knowledge cannot shrink.",
        "Every node prints what it holds whole, only listings of distinct objects grouping by name, and every finding over a size limit carries one shared sentence naming it a design fault.",
    ),
    tests=(
        F + "nodes/expected/check.txt::This is no simple error but a design fault",
        F + "deep/cases::area-full",
    ),
)

rollup = Decision(
    summary="A dependency between parts of different wholes must be repeated by the parts just below their nearest common whole, so each level's picture is the roll-up of the level below.",
    because=(knowledge_system.second_layer,),
    options=(
        Rejected(
            "Dependencies declared only at the level a writer happens to know",
            why="A dependency known only at one level leaves the levels above it with a picture that is not their roll-up.",
        ),
    ),
    why="Each level's picture is the roll-up of the level below, so a reader at any level sees the dependency that reaches it.",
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
        Rejected(
            "Areas by references alone, which left a guide's sections in the whole system",
            why="A guide's sections belong to the module owning their file, while references alone left them in the whole system.",
        ),
    ),
    why="An object is found in the area of the module owning its file, so only session-wide knowledge is left to the whole system.",
    tests=(F + "clean/expected/area-system.txt", F + "guides/expected/area-system.txt"),
)

derived_status = Decision(
    summary="Whether a criterion is met is derived from the tests it names and never stored.",
    because=(control.knowledge_true,),
    options=(
        Rejected(
            "A passed status recorded on each criterion or test case",
            why="A stored status is runtime state that is false a month later, while a derived one is recomputed on every run.",
        ),
    ),
    why="A stored status is runtime state that is false a month later, while a derived one is recomputed on every run.",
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
    summary="The briefing says in one line how many checks fail and how many warn, with the command that lists them.",
    because=(knowledge_system.inferred_fails, facts.postponed),
    options=(
        Rejected(
            "Listing every failure and warning in the briefing, which grows without bound",
            why="Listing every failure and warning in the briefing grows without bound until the briefing exceeds its node limit.",
        ),
    ),
    why="A briefing that lists every failure and warning grows without bound, while one line with the command that lists them stays inside the node limit.",
    tests=(
        F + "migrating/expected/briefing.txt::11 failing",
        F + "limits/expected/briefing.txt::6 warnings:",
    ),
)

public_surface = Decision(
    summary="A project imports only from `_meta`, which exports what its classes, rules and custom commands use and nothing else, without underscores.",
    because=(control.knowledge_lean, layered_meta),
    options=(
        Rejected(
            "Projects importing underscore names or inner files, which turns every internal rename into a break in their code",
            why="Importing underscore names or inner files turns every internal rename into a break in a project's code.",
        ),
        Rejected(
            "Exporting the element base and the inspectors too, which makes each a promise no project has asked for",
            why="Every exported name is a promise, and a project has asked for none of the inspectors.",
        ),
    ),
    why="A project imports only what its classes, rules and custom commands use, so every exported name is a promise kept.",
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
        Rejected(
            "A Python-to-TypeScript transpiler or shared code generator, which costs more than maintaining two copies tested against the same fixtures",
            why="A transpiler or shared generator costs more than two copies tested against the same fixtures.",
        ),
        Rejected(
            "Plain TypeScript subclass fields without `.with()`, which disappear under type stripping and leave `types` and runtime checks blind",
            why="Plain subclass fields disappear under type stripping and leave `types` and runtime checks blind.",
        ),
        Rejected(
            "Top-level `node:*` imports, which fail `tsc` in frontend projects or repositories without `@types/node`",
            why="Top-level `node:*` imports fail `tsc` in frontend projects or repositories without `@types/node`.",
        ),
    ),
    why="The TypeScript copy runs directly on Node type stripping, so a project installs nothing and needs no build step.",
    tests=(F + "clean/expected/types.txt", F + "broken/expected/check.txt"),
)

agent_as_intermediary = Decision(
    summary="Model AI agent roles as `Agent(Need)` with `acts_for` and non-exclusive `user`/`agent` fields on `Story` and `Circumstance`, rather than flattening agents into `User`.",
    because=(knowledge_system.agent_roles_checked, users.agents_operate),
    options=(
        Rejected(
            "Treating agent roles as flat `User` objects without delegation links",
            why="Flattening agents into `User` loses who owns the goal and where agent authority stops.",
        ),
        Rejected(
            "Keeping only `Story.user` with an optional `via` tag",
            why="A passive `via` tag hides that agents directly call CLIs, APIs, and probes.",
        ),
    ),
    why="Flattening agents into `User` loses who owns the goal and where agent authority stops, while a separate role keeps both visible.",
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
        Rejected(
            "A maintainer or developer role among the users, which the briefing would then print as a user of the product",
            why="A maintainer role would be printed in every briefing as a user of the product.",
        ),
        Rejected(
            "A warning on words such as maintainer in a user's summary, which a synonym avoids and which fires on honest uses",
            why="A synonym avoids the word and the warning still fires on an honest use.",
        ),
    ),
    why="Building and maintaining the product is how it is made, so the people and agents who do it sit inside its development and not across its boundary.",
    text=(
        "Building and maintaining the product is how it is made, so the people and agents who do it sit inside its development and not across its boundary.",
        "Their need enters as a `Quality` with a measurable target such as maintainability, and the way the work is done as a `Constraint`.",
        "A guide for work on the project itself hangs on a `Situation` that names the moment, with no role behind it, as this skill's own guides do.",
    ),
    tests=(
        F + "clean/expected/types-group.txt::never someone who builds or maintains it",
    ),
)

used_from_declared_entries = Decision(
    summary="A code file is used only when imports, or paths that scanned code and shell scripts name, reach it from an entry declared once already, read from its text by the same small rules in both languages.",
    because=(
        knowledge_system.unused_code_fails,
        constraints.standard_library_only,
        product.fast_gate,
    ),
    options=(
        Rejected(
            "Ownership by directory alone, which calls a dead file inside a module owned",
            why="A dead file inside a module is still dead, though ownership by directory calls it owned.",
        ),
        Rejected(
            "A rule each project opts into, which the project that needs it never declares",
            why="A project that needs the rule never declares it, so its dead files stay.",
        ),
        Rejected(
            "Taking every `__main__` guard as an entry, which keeps any leftover script, while a script someone runs is a `Command`",
            why="Every leftover script keeps a `__main__` guard, while a script someone runs is a `Command`.",
        ),
        Rejected(
            "Python's `ast` and the TypeScript compiler, one of which each copy lacks and the other is a dependency",
            why="Python's `ast` and the TypeScript compiler are a dependency in one copy or missing in the other.",
        ),
        Rejected(
            "An exemption list of its own beside the `Decision` whitelist",
            why="A second exemption list beside the Decision whitelist repeats the same idea and drifts from it.",
        ),
    ),
    why="A file nothing reaches is still read and maintained, so it leaves unless a Decision says why it is right as it is.",
    text=(
        "Only whole files are judged, and only Python, TypeScript, JavaScript and `python`, `node`, `bun`, `deno`, `tsx` or `bash` shebang scripts, so an unused function or another language passes.",
        "A string or shell word naming a project file from the file's directory or the root, or after a variable's `/` in a shell, is an edge outside the knowledge package.",
        "A name computed at run time is not followed, so what only that loads is declared in `Module.entries`.",
        "A workspace package and a `#` import follow every condition of `exports` or `imports` to files the project has, so one naming only build output reaches no source.",
    ),
    tests=(
        F + "used/cases::check",
        F + "used/cases::where-alias",
        F + "used/cases::where-path",
    ),
)

requirements_ground = Decision(
    summary="Only a confirmed feature, story, criterion or quality grounds a choice, never a goal, fact or unconfirmed requirement, and no `Unknown` or class-wide reason stands in.",
    because=(knowledge_system.builtin_reasons, governance.reasons),
    options=(
        Rejected(
            "Accepting any object, or an explicit `Unknown`, as a reason, which let work be built for nobody and pass",
            why="Any object or an `Unknown` lets work be built for nobody and pass the check.",
        ),
        Rejected(
            "Letting an unconfirmed requirement ground a choice, which invites an agent facing a failing check to invent one",
            why="An agent facing a failing check would invent the requirement that grounds its choice.",
        ),
        Rejected(
            "A project's rule class giving its instances one reason, which grounds every instance without naming who needs it",
            why="One reason on a rule class grounds every instance without naming who needs it.",
        ),
    ),
    why="A goal or a fact says why something could matter, not who wants what, so a chain ends only at a requirement someone confirmed.",
    text=(
        "A goal or a fact says why something could matter, not who wants what, so a chain ends only at a requirement someone confirmed.",
    ),
    tests=(F + "traceability/expected/check.txt",),
)

needs_carried_with_meta = Decision(
    summary="What the skill requires of every project ships in the meta-code as confirmed qualities under one refined root, and a meta-code rule rests on the one it protects.",
    because=(knowledge_system.carried_needs, knowledge_system.builtin_reasons),
    options=(
        Rejected(
            "Asking only any object of a rule or standard as its reason, which drops the proof that someone needs it",
            why="Any object as a reason drops the proof that someone needs it.",
        ),
        Rejected(
            "Each project restating these needs and asking its user to confirm them, which repeats one question in every project",
            why="Each project would restate the same needs and ask its user the same question again.",
        ),
        Rejected(
            "One quality for staying under control, which every choice could name, so it would ground anything",
            why="Every choice could name one quality for staying under control, so it would ground anything.",
        ),
        Rejected(
            "A reason as a sentence on each rule class, which no other object can rest on",
            why="A sentence on a rule class can be rested on by no other object.",
        ),
    ),
    why="A project's graph does not load the skill's own knowledge, so what travels with the meta-code is the only requirement every project shares.",
    text=(
        "A project's graph does not load the skill's own knowledge, so what travels with the meta-code is the only requirement every project shares.",
        "The root is refined, so naming it fails and a dependent has to say which part it rests on.",
        "The skill delivers them and none answers an arc42 chapter, so they neither add work to a project nor spare it any.",
    ),
    tests=(F + "reasons/expected/qualities.txt", F + "reasons/expected/check.txt"),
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
        Rejected(
            "Keeping standards, rules and layout conventions under `architecture/` with guidance edits only, which leaves repo norms invisible to completeness checks and buried in `(whole system)`",
            why="Repo norms under architecture are invisible to completeness checks and buried in the whole system.",
        ),
        Rejected(
            "Putting every file placement rule into `Standard`, which prints all layout details in every briefing and exhausts the briefing's node limit",
            why="Every briefing would print all layout details and exhaust its node limit.",
        ),
        Rejected(
            "Checking governance completeness only with a warning, which lets projects skip layout or knowledge-maintenance rules indefinitely",
            why="A project would skip its layout or knowledge-maintenance rules indefinitely.",
        ),
    ),
    why="Governance sits above architecture, so repository norms are checked and queried without mixing into what the system is made of.",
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
