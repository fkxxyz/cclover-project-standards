from .._meta import Code, Guide, Point, Section
from ..requirements.features import knowledge_system
from ..requirements import facts, users
from .. import guides, skill

schema = Guide(
    summary="How to lay out a knowledge package, connect code objects and rules, subclass classes and relations, and author guides or rendered pages.",
    when=users.knowledge_schema,
    title="Knowledge schema, rules, and rendering",
    why=(
        "The meta-code enforces class contracts, relations, code checks and rendering, so knowing its hooks prevents failed runs and duplicated checks.",
        "Keeping schema, rules and rendering separate from everyday object guidance keeps routine knowledge edits lean.",
    ),
    serves=(knowledge_system.abstract_check,),
)

package = Section(
    of=schema,
    summary="The package",
    items=(
        Code(
            "text",
            (
                "knowledge/             Python (`python -m knowledge`)   TypeScript (`node knowledge/main.ts`)",
                "  _meta/               copied from this skill, never edited",
                "  __init__.py          project = Project(name=...)      in main.ts: new Project({ name })",
                "  __main__.py          main()                           in main.ts: await main(project)",
                "  requirements/        requirements and facts, importing nothing from architecture or governance",
                "  architecture/        software architecture objects, importing only requirements and architecture",
                "  governance/          standards, placements, rules, and managed file definitions",
            ),
        ),
        Point(
            "`Project` configures `name`, `reason_limit` (default 20), `check_timeout` (default 3s), and optional `command`.",
            why="Setting `reason_limit=None` disables that warning, and `check` runs with no per-check timeout.",
        ),
        Point(
            "Import direction is the layering: requirements at the bottom, software architecture above them, and repository governance on top.",
            why="Requirements rest only on requirements and facts, architecture rests on requirements and architecture, and governance may reference both without either resting back on governance.",
            more=(
                "If a rule still holds when the product changes repository layout or knowledge tooling, it belongs in `architecture/`; otherwise it belongs in `governance/`.",
            ),
        ),
    ),
)

connected = Section(
    of=schema,
    summary="Staying connected to the code",
    opens="you connect a code file, a command, a rule, or a path to the knowledge",
    items=(
        "An agent may read the briefing, search, and edit code without touching an object, and nothing in prose notices.",
        Point(
            "Every object that describes code checks itself against the code in the lightweight gate and every briefing, and what code states is derived rather than written.",
            why="What is not written cannot drift.",
            see=lambda: guides.verification.layers,
        ),
        Point(
            "A class describing code subclasses `CodeObject` and implements abstract `check()`; code is reached through `check()`, never through a meta-code attribute.",
            why=facts.modules_differ,
            more=(
                "Each project chooses how to check: directory and imports for Python, entry and compiler for TypeScript, or build target for native code.",
                "A `Module` subclass implements `owns(path)` returning match length so `where` and area rollup map files to modules.",
                "A module whose own objects or data name the files loaded by name overrides `entry_files`, so a file nothing lists still fails.",
            ),
        ),
        Point(
            "Every command an agent is told to run is a `Command` subclass instance naming its module in `of` and its `line`, placeholders written `<name>`.",
            why="A command written as free text stays in every guide after it is renamed or loses a flag, and nothing fails.",
            more=(
                "A program with another proof is a project's own subclass with `check()`: Python `class Script(Command)`, TypeScript `class Script extends Command` with `override check()`.",
                'Bind each to a name, `tool = Script(summary=..., of=module, line="bin/tool <item>")` (TypeScript `new Script({...})`), and place `tool` in the `items` of a section.',
                "`HelpCommand` is one verified through its help, its leading words run with `--help`, so declare it, or subclass it to check more, only for a program whose `--help` prints and does nothing else.",
                "A guide or page places the object, or cites it with `see`, where it would write the command, and one that none cites fails.",
                "A span or code line running a declared program of the project, or a declared family of an outside one, must match a command and its flags; a span naming the project's program alone, or before `...`, runs nothing.",
            ),
        ),
        Point(
            "A whole-project invariant is a `Rule` subclass whose `check()` scans what it governs; override `warn()` on a `CodeObject` or `Rule` only for a notice that violates no requirement yet.",
            why="A warning keeps a soft limit or a reason many objects name visible in every briefing's health line, while what a requirement forbids fails.",
            more=(
                "A check or `warn()` that raises reports as a failure in the health line, and one that exceeds `check_timeout` is counted apart as unfinished, neither breaking the briefing.",
            ),
        ),
        Point(
            "Whatever has no owner fails by default: a Markdown file no `Generated`, `Document` or `Evidence` names, a top-level path no module owns, and a code file no entry reaches.",
            more=(
                "Entries are the knowledge package, the files a `Command` line names, the files tests name or an `EveryTestIsReferenced` glob matches, and `Module.entries` globs for what code loads by name, a framework loads or a tool reads.",
                "Imports are followed from them in Python, TypeScript, JavaScript and extensionless shebang scripts, file by file, so another language and an unused function go unnoticed.",
                'A string or shell word in them, or in a reached shell script, that names a project file from its directory or the root is followed too, as is a shell word after `$here/` or `$(dirname "$0")/`.',
                "Paths written inside the knowledge package are mentions, not uses, so a file its code runs is named in that module's `entries`.",
                "A workspace package's name and a `#` import are followed through `package.json`, only to files the project has.",
                "`where` names the entry that reaches a file, and `EveryFileIsUsed.whitelist` carries an exception with a `Decision`.",
                "`EveryFileIsDocument` and `EveryPathHasPart` add reasoned whitelists to the first two, and the latter `exclude` globs.",
                "Every module over 20 recursive non-generated files fails without guide sections citing its code with `Source` unless whitelisted in `EveryLargeModuleHasGuide` with a `Decision`.",
                "A meta-code rule class rests on the `control.*` quality it protects, so declare it with parameters and exceptions only; a project's own `Rule` subclass, of one of them too, needs `because`.",
                "Use `EveryTestIsReferenced(glob)` for tests, and `FileLineLimit` / `DirectoryFileLimit` for size bounds.",
                "Every project must cover all three `GovernanceKind` pillars (`layout`, `workflow`, `knowledge`) via `Placement`, `Standard`, or `Rule`, or `check` fails just like an unanswered arc42 chapter.",
            ),
            see=lambda: guides.verification.coverage,
        ),
        Point(
            "Whenever you add a project-specific knowledge class, rule, placement convention or rendered page, record how to edit, extend and render it in `governance/` in the same change.",
            why="Knowledge-system conventions left undocumented make later sessions edit rendered files by hand or misplace new objects.",
        ),
        Point(
            "A known gap fails the check, never waiting as a warning.",
            why="A gap that only warns mistakes an unfinished knowledge system for a complete one, and a project part-way migrated is a project whose check fails.",
            more=(
                "A hand-written file therefore holds a `Decision` saying why it stays prose, and a file no object names fails until it becomes objects or is deleted.",
                "What no check can see is whether a summary still matches the code.",
            ),
            see=lambda: skill.briefing,
        ),
    ),
)

classes = Section(
    of=schema,
    summary="Defining classes",
    opens="you define a custom class, field, flag or element",
    items=(
        "`python -m knowledge types` groups every class and element by the file that defines it, and opening a group or a name prints its question, arc42 chapter, flags, parameters, and relations; these rules govern extending them.",
        Point(
            "Declare subclass attributes as annotated fields with no decorator in Python, or use `new Class({...})` and `Base.with(...)` in TypeScript; fields without defaults become required constructor parameters.",
            more=(
                "No field may take the name of a method of a base class.",
                "An element takes its required fields positionally, and in TypeScript the others in one options object after them.",
                "Set `question` on a subclass to give it its own line in `types` (otherwise it is counted under its parent).",
                "Override `tag()` for short query-line tags and `binding()` for edit-time constraints; `entry()` controls compact rule output, while `show` reflects every field and relation.",
                "Set `cascades = False` to count an object with its module's counted objects instead of listing it as a rule (`Debt` and `Evidence` do this by default).",
            ),
        ),
        Point(
            "Class flags set lifecycle and visibility: `chapter` binds an arc42 chapter, `collect` fails unreferenced objects, `acyclic` forbids cycles, `full` prints every instance in the briefing, and `anywhere` allows module-less objects.",
            why="An arc42 chapter with no object fails, and `anywhere` is reserved for system-wide objects or self-checked pointers.",
            see=(lambda: guides.objects.lifecycles, lambda: guides.objects.layers),
        ),
        Point(
            "`reasoned` names the field requiring an object reference, and on a `grounded` class that field must lead to a confirmed feature, story, criterion or quality.",
            why="A goal, fact or unconfirmed requirement grounds nothing, so a choice nobody needs fails instead of passing on whatever object it names.",
            more=(
                "An inferred requirement is `provisional`, failing the check and grounding nothing until the user confirms it, and a product need that no requirement states is asked for, never invented.",
            ),
        ),
        Point(
            "A `Module` follows a `Concept` by naming it in `because`, and a `Situation` is a user or agent moment distinct from a runtime `Scenario`.",
            more=(
                "A `Scenario` names modules or actors in `involves` and the features, stories, criteria or qualities it exists for in `serves`.",
            ),
        ),
    ),
)

relations = Section(
    of=schema,
    summary="Relations",
    opens="you declare a field's relation or which classes it may join",
    items=(
        "Every field holding objects declares one of seven relations in `relations`, constrained by `JOINS` (printed by `types`); a field with no relation or an unlisted pairing fails the check.",
        Point(
            "`COMPOSITION` (`parent`, `of`) defines acyclic part-whole rollup, and `USE` (`depends_on`) names module dependencies checked by layering rules.",
        ),
        Point(
            "`SATISFY` (`satisfies`) names the module responsible for a feature, story, or quality before it is built, while `VERIFY` (`evidence`, and path-based `tests` on verifiable claims) proves a claim holds.",
            why="Every module needs a confirmed feature, story or quality that it, its whole or a part satisfies, every story a module, and every quality a module for it or for a quality refining it.",
        ),
        Point(
            "`APPLIES_TO` (`when`, `acts_for`, `user`, `agent`) scopes an object to the situation, user, or agent it serves.",
        ),
        Point(
            "`RESTS_ON` (`because`, `serves`, `solves`, `concerns`, `involves`, `runs`, `uses`) means a target change requires re-judging the dependent.",
        ),
        Point(
            "`TRACE` (`see`, `items`, `options`) is a citation or category only: it keeps targets from collection without placing an object in an area.",
        ),
    ),
)

rendering = Section(
    of=schema,
    summary="Guides and pages",
    opens="you write a guide, a page or a section",
    items=(
        Point(
            "A guide's, document's, or page's `when` references `Situation` objects so trigger wording has one source.",
            why="A separate sentence restating the situation drifts apart; a `Document` may use a sentence only until requirements define situations.",
        ),
        Point(
            "A `Guide` is agent-only (`guide <name>`), while a `Page` (`Generated`) renders a tracked file for a framework or person and fails `check` if missing or stale.",
            why="Both compose `Section` objects whose `of` is the guide, page, module, or parent section and whose summary is the heading; edit objects and run `render`.",
            see=lambda: guides.objectifying.files,
        ),
        Point(
            "An agent's story is named, itself or through a criterion, in the `serves` of a `Guide` or `Page`, or the check fails.",
            why="An agent remembers nothing, so what no guide takes a fresh one through does not exist for it, and the briefing lists each agent's guides from this relation.",
        ),
        Point(
            "Sections render in creation order, and consecutive items of one kind form a single block.",
            more=(
                "Sentences form a paragraph, points and questions a list, steps a numbered list, and principles a bold claim with numbered premises and `so`.",
                "`Command` objects form a bash block, `Code` a fenced block in its language, `Source` a code-index table, `Case`/`Rejected`/`Measure` tables, and guides or documents a situation routing table.",
            ),
        ),
        Point(
            "`see` renders parenthetical citations (`guide <name>`, `area <module> guide`, page or document path, or verified `Source`), and `Anchor` checks cited headings in hand-written files.",
        ),
        Point(
            "Name a section and write its opening condition, or a Situation, for an agent that has not read the content: what it holds in words it knows, and when in facts it can see.",
            why="Measured 2026-12-29: a section named by a coined term and opened on the judgment it taught was opened by none of 191 defect sessions in two weeks.",
            more=(
                "Make the condition as wide as the content's use, not the moment of the one incident that prompted it.",
            ),
        ),
    ),
)
