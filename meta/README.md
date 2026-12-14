# Meta-code: knowledge objects and the briefing

The design of the base classes and the runner every project copies into its `knowledge/` package. Read before writing or changing them, their class library, or their fixtures, and when a project needs the exact classes and commands. What a project does with them, and why, is `references/briefing.md`.

Status: the Python implementation, its fixtures, `meta/test` and `meta/update` are built; the TypeScript implementation is design only and is written after the model has settled in use. The exact output formats are the fixtures' expected files; the first-layer budget is each project's own (`Project.budget`); a check's time limit is a worker thread the runner stops waiting for, so a timed-out check keeps running until the process ends.

## Parts

| Path | What |
|---|---|
| `meta/python/_meta.py` | the base classes and the runner for Python projects |
| `meta/typescript/_meta.ts` | the same for projects that have only Node, so a TypeScript project never needs Python |
| `meta/fixtures/<case>/` | a small knowledge package, written in each language, with the one expected output both must print |
| `meta/test` | runs every implementation on every fixture and compares its output byte for byte with the expected one (`meta/test --write` records the current output: read the diff, since the expected files define the behavior) |
| `meta/update` | copies the current implementation into the projects named, then runs their check |

Both use the standard library only and run with no build step: `python3` for one, `node` with type stripping for the other, so the TypeScript uses erasable syntax only. They are two copies of one behavior; the fixtures are the definition of that behavior, so a change to either starts with a fixture.

## A project's knowledge package

```
knowledge/
  _meta.py            copied from this skill, never edited
  __init__.py         project = Project(budget=..., check_timeout=...)
  __main__.py         runs the runner: `python -m knowledge` is the command AGENTS.md names
  requirements/       requirements; imports nothing from architecture
  architecture/       one file per kind, a file growing too large becoming a package
```

A TypeScript project has the same layout with `.ts` files and runs `node knowledge/main.ts`.

**Import direction is the layering.** A file imports only what it references, and Python refuses a circular import, so references form layers by construction: requirements, goals, and constraints at the bottom; evidence, then decisions; then modules, which name the decisions that shape them; then what references modules, such as rules, scenarios, nodes, and debts.

## Objects

Every object is an instance of `KnowledgeObject` or a subclass, bound to a module-level name in the knowledge package.

- **Identity is the binding:** `architecture.decisions.broker_in_cpp`. The runner imports every submodule of the package and names each object from the globals of the module that created it (an import elsewhere is not a binding); an object bound to no name, or to two, is a check failure. Objects live in submodules, never in `__init__.py`, which holds only `project`.
- **Attributes are constructor parameters.** Every object has `summary`, the line queries print, and may have `text`, a tuple of further sentences. A subclass declares its own as annotated fields, with no decorator (the base makes it a keyword-only dataclass); a required one has no default, so leaving it out is a `TypeError` at import. A subclass that sets its own `question` gets its own line in the briefing's types; one that does not is counted under its parent.
- **References are attributes holding objects**, directly, in a list, tuple, or dict, or inside an element. The runner finds them by walking the attributes; nothing declares them a second time. A reference to an object defined later is written `lambda: module.name`, resolved after every module is loaded; it is how two guides cite each other without a circular import, and one that does not resolve is a check failure.
- **Every string is one sentence:** no line break, at most 240 characters, no second sentence. A field that needs several holds a tuple of them. The limit is a check failure, never a warning, because it is the only thing that keeps prose from growing back inside an object.
- **Elements are the statements objects are written in:** `Point(claim, why, more, see)`, `Step(do, how, more, see)`, `Case(when, do, see)`, `Question(ask, more, see)`, `Rejected(option, why, see)`, `Measure(what, value, unit, method, see)`, `Principle(claim, because, so, see)`, `Command(line)`. They are values inside a field, not objects: they have no name and are reached through the object that holds them. `more` holds sub-items; `see` what the element cites.
- **Code is referenced by the check, not by an attribute.** Which directory, file, symbol, or build target an object describes is whatever its `check()` reads; the meta-code never interprets it.

## Classes

A class's behavior is set by class attributes, inherited like any other:

| Attribute | Meaning |
|---|---|
| `question` | what an object of this class answers, in a sentence: for an arc42 class, the chapter's intent. Printed by `types`, so the writer sees the purpose before writing |
| `chapter` | the arc42 chapter it answers, or none |
| `full` | objects of this class are printed in full in the briefing |
| `collect` | an object of this class that nothing references is a check failure, so it leaves |
| `acyclic` | a cycle of references through objects of acyclic classes is a check failure; construction order already prevents one, so this catches an object mutated after creation |

`check(self) -> list[Problem]` returns nothing by default. A class that describes code inherits from `CodeObject`, where `check` is abstract, so the project must implement it before it can create one.

**The standard library:**

| Ch. | Class | Parameters beyond `summary` | Rules |
|---|---|---|---|
| 1 | `Problem` (what goes wrong without the product) | | |
| 1 | `Goal` | `solves` (problems), `metrics` (sentences: how one tells it is achieved) | full |
| 1 | `User` | | collect |
| 1 | `Circumstance` (what holds of a user's situation that the product must work within) | `of` (a user) | |
| 1 | `Situation` (where a user comes to the product; not arc42's runtime `Scenario`) | | collect |
| 1 | `Feature` (a capability and where it stops; one without `parent` is top-level) | `parent`, `serves` (goals), `qualities`, `excludes` (sentences) | acyclic |
| 1 | `Story` | `of` (a feature), `user`, `want`, `so_that`; optional `situation` | |
| 1 | `Criterion` (an observable condition that a story is met) | `of` (a story), `tests` (`path::name`), `manual` (a sentence) | |
| 1, 10 | `Quality` (a non-functional requirement) | optional `kind` (a `QualityKind`: PERF, SEC, REL, SCALE, UX, MAINT, PORT, OPS), optional `target` | |
| | `Fact` (an observation about the world the method rests on) | `evidence` | collect |
| 2 | `Constraint` | | |
| 3 | `Actor` (a person or external system at the boundary): `CodeObject` | `uses` | |
| 4 | `Strategy` | `because` | |
| 5 | `Module`: `CodeObject` | `responsibility` (its summary), `parent`, `depends_on`, `because` | acyclic |
| 6 | `Scenario` | `involves` | |
| 7 | `Node` (a role a machine plays; bound values stay in Environment) | `runs` | |
| 8 | `Concept` (a practice many modules follow; a module names it in `because`) | `rule` | collect |
| 9 | `Decision` | `because`, `options` | collect, acyclic |
| 11 | `Debt` | `concerns` (what a debt waits for or why it is declined is the project's, as classes of its own) | |
| 12 | `Term` | | |
| | `Evidence` | `material` (a path, checked to exist) | collect, acyclic |
| | `Rule` (over the whole project): `CodeObject` | | |
| | `Standard` (session-wide guidance outside arc42) | `rule` | full |
| | `Document` (prose that is not one object, such as a guide): `CodeObject` | `path`, `when`; optional `unmigrated` | |
| | `Generated` (a tracked file rendered from objects, for a reader that cannot run a command): `CodeObject` | `path`; abstract `render()` | |
| | `Guide` (guidance for one moment of a task, which only agents read; the summary says when to read it) | `title`, `why` | |
| | `Page` (a file composed of sections like a guide, for a framework that loads it by path or for a person): `Generated` | `title`, `why`, `front` (YAML front matter as key and value pairs) | |
| | `Section` (a part of a guide, a page, or another section; the summary is its heading) | `of`, `items` | |
| | `Anchor` (a heading or a bold paragraph opening in a hand-written file, which objects cite) | `file` | collect |

**Requirements hold only what still holds a month later.** Status, priority, tasks, test results, and acceptance stages belong to sessions, Git, or a tracker, not to the repository. Whether a criterion is met is derived, never stored: a test it names exists, a person checks it as `manual` says, or it is a gap; a criterion's default check fails a test whose file is missing or does not contain its name, and a project overrides it for a stricter one. A known defect not yet fixed is a `Debt`. Every requirement class and `Fact` derives from `Premise` and has `provisional`, which marks what an agent inferred and the user has not confirmed. References point down: a requirement may reference only requirements, facts, and terms, a fact only facts, evidence, and terms, and the architecture and the guides reference both, which is how a guide's wording comes from the requirement it rests on. The check fails a reference upward, a story with no criterion, a criterion with no story unless it is provisional, and a top-level feature serving no goal. Each provisional object, each provisional criterion still in no story, each criterion nothing verifies, and each quality with no target is a warning listed one by one in every briefing until it is resolved, so what waits for the user is in front of them each session.

`Evidence` and `Document` implement `check` themselves (the path exists). A `Document` whose prose is still to become objects lists the arc42 chapters in `unmigrated`: while it exists, those chapters need no object and the briefing and `check` warn, naming it and counting its Markdown files. Deleting the files deletes the document (its path check then fails until the object goes), so the warning shrinks with the work and no hand-kept list exists to forget. A `Generated` object's check fails when its file is missing or differs from `render()`, so a file edited by hand is caught. Only a file that a framework loads by its path or a person reads is rendered, because neither can run a command; a guide, read only by agents, is printed by `guide <name>` and never written, since a file beside its objects is a second copy someone edits. A guide or page renders its sections in the order they were created, each section's items in order, a run of one kind forming one block: sentences a paragraph, points and questions a list, steps a numbered list, principles a bold claim followed by its numbered premises (a premise that is an object renders its summary) and its consequences, commands a code block, cases, rejected options and measures a table each, and guides and documents placed among the items a table of what to read when. `see` renders a citation: (`guide coding`, "Restraint") for a guide's section, (`README.md`, "Install") for a page's, the path for a document. An `Anchor` checks that its file has a heading or a bold paragraph opening with its summary. The library also provides `EveryFileIsDocument(glob)`, a `Rule` the project instantiates so a new document cannot go unregistered. A project that splits decisions further, into trade-offs and findings, subclasses.

Every object has `tag()`, empty by default: a subclass returns a few words (a debt's state, say) and every query line shows them after the name, so a reader can choose among many objects by more than the summary. Every object also has `detail()`: what a reader about to change the code it governs needs beyond the summary, without opening another file. A concept's is its rule and a decision's the options it rejected; a project adds what its classes hold, such as the file a record lives in or the Views a module's mechanism is written in. Only `where` prints it, under the object's line, and the owning module's under the heading: the reader who holds a path is the one about to change it, and the one other queries would send to a second file.

**Modules nest, and the nesting is the architecture's recursion.** A module with a `parent` is a part of it; one without is an area, and the briefing lists only areas, so its size does not grow with depth. `area <module>` works on any module: it prints what it depends on, what uses it, its parts, then the objects that reference it or any part of it, so a reader walks down one level at a time. Any other object belongs to the areas of the modules it references or that reference it, one step only, and to the area of the module owning the file it is defined in, unless that module owns the knowledge package itself. One that touches no module belongs to the whole system, except a requirement or a fact, which `requirements` and `dependents` reach.

`depends_on` names the modules a module needs. The runner fails a module that depends on itself, its whole or its part (containment is not dependency), a loop of dependencies, and a dependency between parts of different wholes that the wholes do not repeat: when `a` depends on `b`, the part containing `a` that sits just below the nearest common whole must depend on the one containing `b`, so every level's dependency picture is the roll-up of the level below it and cannot disagree with it. What a project's `check()` compares with the code (the real imports against `depends_on`) is its own.

## The project object

`Project`, one per package, in `knowledge/__init__.py`:

- `name`: printed in the briefing's title.
- `budget`: the first layer's limit in estimated tokens, counted as UTF-8 bytes divided by 4, rounded up, so both implementations agree.
- `check_timeout`: seconds the briefing gives each `check()` (default 3); `check` gives them no limit.

## Commands

| Command | Does |
|---|---|
| (none) | prints the first layer: every `full` object in full, goals first; then each class with its question and object count; then each area with its responsibility; then the commands for asking further, by what the reader holds; then the size against the budget; then the health line (`clean`, or the failures counted and every warning listed on its own line; warnings never fail). It always prints: a `check()` that raises or exceeds its time is an entry in the health line, never a failure of the command; only an import error stops it, and that is printed as the one thing to fix |
| `check` | exits non-zero listing every failure: what each `check()` returned or raised; an object bound to no name or to two; a string over the sentence limit; a reference that does not resolve; a `Generated` file that is missing or differs; an unreferenced `collect` object; a cycle through acyclic classes; a module dependency that breaks the rules above; an arc42 chapter with no object that no `unmigrated` Document covers; a first layer over budget. Warnings (each `unmigrated` Document) are listed after, and do not change the exit status |
| `area <module>` | what the module depends on and what uses it, its parts, then every object of it and its parts, grouped by class, one summary line each; `area system` prints what touches no module, requirements and facts aside |
| `where <path>` | the module that owns a file or directory and its area, as `area` prints it plus what the wholes above it follow, each object with its `detail()`: what binds a change to the file, in one call. Needs the module class to say which paths it owns (`Module.owns`); agents start from a file or a symptom, rarely from a module name |
| `list <class>` | every object of the class, one summary line each, such as `list Debt` |
| `dependents <name>` | everything that references it, directly or not, each marked with its distance; for judging a change to a premise, which no check can do |
| `chain <name> [depth]` | what rests on it as a tree (default depth 3): each object once, under the first one that reaches it, with the field that holds the link; where `dependents` answers how far a change reaches, this answers through which relation |
| `types` | every class in effect, with its question, chapter, and parameters |
| `render` | writes every `Generated` file whose content differs from its rendering, and names them |
| `requirements [situation]` | features, their parts, stories and the stories' criteria, each criterion tagged with its tests, `manual`, or `gap`, then the criteria in no story; given a situation, only the stories that happen in it. The briefing names this command when the project has requirements |
| `guide <name>` | prints a guide as Markdown, named by the last part of its name, which the check keeps unique; the briefing names this command when the project has a guide |

Output is deterministic: objects in name order, no timestamps, no absolute paths.

## Versions

`_meta` states its version in its first lines. `meta/update <project>...` copies the implementation matching each project's language, runs `check`, and prints what changed. Because a project's own classes and settings live in its own files, an update is a plain overwrite. A project that needs a change gets it here, with a fixture, and then by update; a patched copy drifts from every other project.
