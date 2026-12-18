from .._meta import Code, Guide, Point, Question, Section, Step
from ..requirements import facts, product, users
from .. import guides, skill

objects = Guide(
    summary="What knowledge objects and the briefing are, and how they are written, checked and rendered.",
    when=users.knowledge_change,
    title="Knowledge objects and the briefing",
    why=(
        users.search_reflex,
        "So what every session needs arrives from one command, printed from checked objects and measured against its budget on every run.",
        "The meta-code checks what you write, so knowing what it checks saves a failed run.",
    ),
)

every_fact = Section(
    of=objects,
    summary="Every fact belongs to an object",
    items=(
        Point(
            "Nothing architectural lives outside an object: every module, actor, machine role, constraint, practice, decision, piece of evidence, debt and requirement is one.",
            why="Prose that no mechanism reads drifts unnoticed, whereas an object is checked, queried and referenced.",
            more=(
                "A machine role states what it requires and runs, never what its host is doing.",
            ),
            see=(
                lambda: what_an_object_buys,
                lambda: guides.environment.what_is_machines,
            ),
        ),
        Point(
            "Objects are written in the project's own language, Python or TypeScript, as instances of classes this skill provides and the project extends.",
            why="A reference is a variable and a required attribute is a constructor parameter, so a deleted premise fails import, a rename uses editor refactoring, and the language checks what a text format would need a parser for.",
        ),
        Point(
            "A reason is a reference to its premises, and prose holds only what structure cannot say: the weighing, the mechanism, or the intent.",
            why="A module names what shapes it, a decision its premises and options, and a rule or constraint what it serves; prose stays in `text` or in a `Document` the object points to.",
            see=lambda: classes,
        ),
        Point(
            "A class needs two instances; an object needs a reason.",
            why="An abstraction with one instance is a layer to read and nothing to share, whereas one goal, constraint or piece of evidence earns an object as soon as something else refers to it.",
            more=(
                "Create a class only when at least two instances share its attributes or a rule applies to all of them, and let each instance set only what differs.",
            ),
        ),
        Point(
            "arc42 is a set of questions, not a set of files.",
            why=users.stuffs_arc42,
            more=(
                "Each standard class answers a chapter and carries its question; run `types` before writing an object, and write only what answers it.",
                "A chapter with nothing to say holds an ordinary object saying so, such as a node whose summary is `not deployed yet`.",
            ),
        ),
    ),
)

what_an_object_buys = Section(
    of=objects,
    summary="What an object buys, and how to find them",
    items=(
        Point(
            "An object buys four things, and each is a reason to make something an object or an attribute instead of text.",
            why=product.drifting_prose,
        ),
        Point(
            "A check: required attributes are constructor parameters, closed vocabularies are types, dangling references fail import, and `check()` compares code objects with the code.",
            why="Without it, a wrong or missing statement fails nothing.",
        ),
        Point(
            "A query: `area`, `list` and `dependents` return objects by what a reader chooses by.",
            why="Without it, the reader assembles a picture from searches.",
        ),
        Point(
            "One source: what several objects share is one object they reference, so a change is made once and its dependents are found.",
            why="Without it, every copy drifts.",
        ),
        Point(
            "A node others can reference: a module, decision, debt or scenario names it, so a changed premise finds its dependents and an unused rule is caught.",
            why="Without it, the dependency is a mention in prose that nothing follows.",
        ),
        Point(
            "Commonality is the means, not the aim: judge each claim, not the old document's shape.",
            why="Bullets, headings and code-path counts say what the author did, not what depends on it; several things share a class because the same check, query or rule applies to all of them.",
            more=(
                "A document stays prose only when you can say which of its claims no object would ever name.",
            ),
        ),
        "Ask four questions of every element, starting from the relations `types` prints for each arc42 chapter:",
        Question(
            "What refers to it, and what does it rest on?",
            more=(
                "Another object needing to name it makes it an object however few share its shape.",
                "A reference points from the dependent to what it rests on, never back and never in a cycle: `dependents` already answers the reverse, and a premise listing its dependents is a second source.",
            ),
        ),
        Question(
            "What notices when it is wrong or missing?",
            more=(
                "If nothing does, or only a text search does, make it a required attribute, a type, or a `check()` over the code it describes.",
            ),
        ),
        Question(
            "Would a reader choose among the objects by it?",
            more=(
                "If so, surface it through `tag()` on query lines rather than burying it in prose.",
            ),
        ),
        Question(
            "Does it repeat across objects with a meaning of its own?",
            more=(
                "A recurring value that carries a rule or explanation, such as a category or a waiting occasion, is an object the others reference rather than a copied string.",
            ),
        ),
    ),
)

layers = Section(
    of=objects,
    summary="Two layers",
    items=(
        Point(
            "The first layer is the briefing, printed by the one command `AGENTS.md` names: goals and session-wide standards in full, the areas to go down into, how to ask further, its size against budget, and its health.",
            why="It never lists objects, because objects multiply and every session would pay for all of them.",
            more=(
                "Areas lists each top-level module with its responsibility.",
                "The classes are not listed: one line says how many there are, and `types` prints each with its question when a session needs a dimension.",
            ),
            see=lambda: modules,
        ),
        Point(
            "A line belongs in the first layer only if it changes the next choice of nearly every session and the session could not guess it.",
            why="Every session pays for every line, so what one query or a guess from a name reaches belongs to the query.",
            more=(
                "A name a session cannot guess, such as a module, a command or a goal, passes; a list of kinds it already knows by name does not.",
            ),
        ),
        Point(
            "The second layer is a query along a dimension: `area <module>` or `list <type>` for one-line indexes, `where <path>` for what binds an edit, and `show <name>` for one object's full fields and relations.",
            why="Deeper material such as a debt's mechanism or a decision's evidence is fetched on demand with `show <name>` rather than loaded into every `where` call.",
        ),
        Point(
            "Only goals and standards print in full, because nearly every session acts differently for knowing them.",
            why="A rule that only some areas need is a `Concept` reached through those areas, not a `Standard`.",
        ),
        Point(
            "Write a summary as a line a reader chooses by: what the module is responsible for, what the rule requires.",
        ),
    ),
)

lifecycles = Section(
    of=objects,
    summary="Lifecycles",
    items=(
        Point(
            "Collected classes leave when nothing references them, and Git keeps them.",
            why="A decision, concept, constraint or strategy lives because something rests on it, so restructuring removes what no longer applies without anyone judging it stale.",
            more=(
                "`types` marks each collected class, and the check fails one that nothing references so it is deleted in the change that orphaned it.",
            ),
        ),
        Point(
            "Debts reference what they concern and carry the condition that makes them worth paying.",
            more=(
                "A paid debt is deleted, and `list debt` is the overview so nothing keeps a second list.",
            ),
        ),
        Point(
            "A changed premise is judged by whoever changes it.",
            why="A deleted premise fails import, while a premise whose meaning changes breaks nothing, so run `dependents` on it and correct or delete what no longer holds.",
            more=(
                "No mechanism can judge a change of meaning, which is the accepted limit of the model.",
            ),
        ),
    ),
)

connected = Section(
    of=objects,
    summary="Staying connected to the code",
    items=(
        "An agent may read the briefing, search, and edit the code without touching an object, and nothing in a document notices.",
        Point(
            "Every object that describes code checks itself against the code in the lightweight gate and in every briefing, and what the code states is derived rather than written.",
            why="What is not written cannot drift.",
            see=lambda: guides.verification.layers,
        ),
        Point(
            "A class that describes code inherits `CodeObject` and implements its abstract `check()` before it can be instantiated.",
            why=facts.modules_differ,
            more=(
                "How to check is the project's choice: a Python package can check its directory and imports, a TypeScript application its entry and compiler, and a native library its build target.",
            ),
        ),
        Point(
            "A rule over the whole project is a `Rule` object whose `check()` scans what it governs.",
            more=(
                "Examples are that every package has a module, no import crosses a boundary, and every document is registered.",
            ),
        ),
        Point(
            "Override `warn()` on a `CodeObject` or `Rule` when a pressure should surface in every briefing's health line without blocking commits.",
            why="Warnings keep structural debt and migration gaps visible every session until resolved or whitelisted.",
        ),
        Point(
            "The briefing prints the check result as one health line: `clean`, or which checks fail and how many, leaving the details to `check`.",
            why="A check that raises or exceeds its time is a failure in that line, never a failure of the briefing.",
        ),
        Point(
            "A known gap is a warning, never silence.",
            why="A silent gap lets a reader mistake an unfinished knowledge system for a complete one, while failing the gate teaches the project to hide it.",
            more=(
                "Prose still to become objects is registered by a `Document` with `unmigrated` naming the arc42 chapters it holds, so those chapters need no objects yet and the warning shrinks as files are deleted.",
                "`clean` appears only when no warnings remain, and the declaration lives beside the prose it describes rather than in a separate list.",
            ),
        ),
        Point(
            "An anomaly already there when a session starts is a loss of control: report it and let the user weigh it rather than repairing it unasked.",
            more=(
                "An anomaly your change introduced is part of your change, and the gate stops the commit until it is fixed.",
                "When an anomaly you did not cause blocks your commit, stop and put it to the user.",
            ),
            see=lambda: guides.refactoring.regaining_control,
        ),
        Point(
            "What no check can see is whether a summary still says what the code does.",
            why="The agent changing the code finds the module's object through the area it touched, and no mechanism forces it to read it.",
        ),
    ),
)

package = Section(
    of=objects,
    summary="The package",
    items=(
        Code(
            "text",
            (
                "knowledge/             Python (`python -m knowledge`)   TypeScript (`node knowledge/main.ts`)",
                "  _meta.py | _meta.ts  copied from this skill, never edited",
                "  __init__.py          project = Project(name=...)      in main.ts: new Project({ name })",
                "  __main__.py          main()                           in main.ts: await main(project)",
                "  requirements/        requirements and facts, importing nothing from architecture",
                "  architecture/        one file per kind, and a package or folder when a file grows too large",
            ),
        ),
        Point(
            "`Project` holds the title's name, the first layer's budget in estimated tokens, the `where` budget, how many objects may rest on one reason, the seconds the briefing gives each check, and optionally `command`.",
            why="The default is three seconds for a check, 8000 tokens for `where` and 20 objects for a reason, `where_budget=None` and `reason_limit=None` turn their warnings off, and `check` gives no limit.",
        ),
        Point(
            "Import direction is the layering.",
            why="A file imports only what it references and circular eager reads fail at import, so requirements and facts sit below decisions, decisions below modules, and modules below what names them.",
        ),
    ),
)

writing = Section(
    of=objects,
    summary="Writing an object",
    items=(
        Point(
            "An object holds only what still holds a month later and still changes what a reader does.",
            why="Progress, plans, next steps and what a session did belong in the report, and Git keeps what was done; an object holding them goes stale and is corrected commit after commit.",
            more=(
                "A debt is a cost the structure keeps imposing until someone acts, never the next step of work in progress.",
            ),
            see=lambda: skill.knowledge_born,
        ),
        Point(
            "An object's name is the module-level name it is bound to, such as `architecture.decisions.broker_in_cpp`.",
            why="Objects live in submodules, never in `__init__.py` or `main.ts`, and one bound to no name or to two fails the check.",
        ),
        Point(
            "Attributes are constructor parameters.",
            why="Python subclasses declare annotated fields with no decorator, while TypeScript instantiates with `new Class({...})` and extends `Base.with({ name: field<T>(default?) })` when adding fields.",
        ),
        Point(
            "A reference is an attribute holding an object, directly, in a tuple, list or dict, or inside an element, and its class names the field's relation in `relations`.",
            why="The runner finds references by walking attributes and each check reads one by its relation, so a field holding objects with no relation fails the check.",
        ),
        Point(
            "A reference to an object defined later is `lambda: module.name` in Python or `() => module.name` in TypeScript.",
            why="It resolves after every module loads, which is how two guides cite each other, and one that does not resolve fails the check.",
        ),
        Point(
            "Every string is one sentence: no line break, at most 240 characters, no second sentence.",
            why="A field that needs several holds a tuple of them, and the limit fails the check rather than warning.",
        ),
        Point(
            "Code is reached through `check()`, never through an attribute the meta-code reads.",
            why="Which directory, file, symbol or build target an object describes is whatever its check reads.",
        ),
        Point(
            "`tag()` returns a few words every query line shows after the name, such as a debt's state.",
            why="A reader then chooses among many objects by more than the summary.",
        ),
        Point(
            "`binding()` returns only what a reader about to change the governed code must know beyond the summary, while `show <name>` prints every field and relation by reflection.",
            why="Only `where` calls `binding()`, so full records such as a debt's mechanism or exit criteria stay out of `binding()` and classes set `cascades = False` when ancestor entries should not repeat in child modules.",
            more=(
                "When a `where` output exceeds `where_budget`, both `where` and `check`/briefing warn with the largest culprits so oversized modules are caught as soon as they grow.",
            ),
        ),
    ),
)

relations = Section(
    of=objects,
    summary="Relations",
    items=(
        "A field declares one of seven relations, named as in UML and SysML, and `types` prints each class's.",
        Point(
            "Each relation joins only the classes `JOINS` lists for it, and `types` prints them.",
            why="Most pairings mean nothing, so a pairing no project has needed fails until the skill adds it with a fixture.",
        ),
        Point(
            "`COMPOSITION` is a part of its whole, as `parent` and `of`.",
            why="Areas roll up along it, and it cannot loop.",
        ),
        Point(
            "`USE` is a module needing another, as `depends_on`.",
            why="The layering rules read it.",
        ),
        Point(
            "`SATISFY` names the module responsible for a feature, a story or a quality, as `satisfies`.",
            why="Once a project has features, every area satisfies one, and every feature is satisfied directly, through a story or through a sub-feature.",
            more=(
                "Whether it is met is its criteria's tests, so a module satisfies what it is responsible for before it is built.",
            ),
        ),
        Point(
            "`VERIFY` is what shows that something holds, as a fact's `evidence`.",
            why="The `tests` field on verifiable claims (criterion, quality, constraint, scenario, concept, decision or rule) is the same relation written as paths (`path::name` on a criterion, or a file path on the rest).",
        ),
        Point(
            "`APPLIES_TO` is the situation, user, or agent an object is for, as `when`, `acts_for`, and a story's or circumstance's `user` and `agent`.",
            why="UML and SysML have no such relation, and this skill needs it because what an agent reads is keyed by its situation.",
        ),
        Point(
            "`RESTS_ON` means that when the target changes the object is judged again, as `because`, `serves`, `solves`, `concerns`, `involves`, `runs` and `uses`.",
            why="It is UML dependency in its general sense, and SysML's allocation is part of it because no check treats a module a node runs differently from one a debt concerns.",
        ),
        Point(
            "`TRACE` is a citation or a category, as `see`, a section's items and a decision's options.",
            why="It shows only that something uses the target, so it keeps an anchor from being collected and never places an object in an area.",
        ),
    ),
)

classes = Section(
    of=objects,
    summary="Classes",
    items=(
        "`python -m knowledge types` lists every class and element with its question and parameters, and these class attributes set how a class behaves.",
        Point(
            "`question` is what an object of the class answers, printed by `types` so the writer reads the purpose first."
        ),
        Point(
            "`chapter` is the arc42 chapter the class answers.",
            why="A chapter with no object fails the check unless a `Document` with `unmigrated` covers it.",
        ),
        Point(
            "A module follows a `Concept` by naming it in `because`, and a `Situation` is where a user comes to the product, not arc42's runtime `Scenario`.",
            more=(
                "A `Scenario` names the modules or actors in `involves` and, once the project has features, the stories, qualities, features, or goals it exists for in `serves`.",
            ),
        ),
        Point("`full` prints every object of the class in full in the briefing."),
        Point(
            "`collect` fails an object of the class that nothing references, so it leaves and Git keeps it.",
            see=lifecycles,
        ),
        Point("`acyclic` fails a cycle of references through objects of such classes."),
        Point(
            "`anywhere` lets an object belong to no module: constraints, strategies, standards, rules, terms, guides, rendered files, documents and anchors.",
            why="They are system-wide by nature, or pointers their own check guards.",
        ),
        Point(
            "`reasoned` names the field holding the reason, and fails an object whose field references no object: `because` on constraints, strategies, concepts, decisions, rules and standards, `when` on guides and rendered files.",
            why="A rule or a choice without a reason is obeyed as authority, and a reason only inferred is a `provisional` premise, warned until a user confirms it.",
            more=("When no reason is known even after asking, pass `Unknown(note)` in `because` (never `when`): it passes `check` while warning in every briefing until replaced or the object leaves.",),
        ),
        Point(
            "A class sets `class_reason`, one sentence, when every one of its instances exists for the same reason, and its instances then need no `because`.",
            why="Without it a project writes one reason to satisfy every rule it instantiates, and that reason says nothing about any of them.",
            more=(
                "The skill's own rule classes set it, and a project's rule class sets its own, while an instance may still add a `because` of its own.",
            ),
        ),
        Point(
            "A reason that more objects name than the project's `reason_limit` warns that it is probably several dimensions.",
            why="A project writes one reason to satisfy every `because`, and the check passes while no dependent has the reason it really rests on.",
            more=(
                "Give each dependent the reason it really rests on, and let a shared reason stand only for what all of them share.",
                "A goal or quality that is several dimensions is refined: each part is a `Quality` with `refines` and a target of its own, and a dependent names the part, since naming the whole fails.",
                "An object may name a reason and a decision that rests on it, since one says what it serves and the other what it builds on.",
                "A `Constraint` limits what the design may choose, so how the project is worked is a premise and not a constraint.",
            ),
        ),
        Point(
            "A subclass that sets its own `question` gets its own line in the briefing's types; one that does not is counted under its parent.",
            more=(
                "A project that splits decisions into trade-offs and findings, or debts by what they wait for, subclasses.",
            ),
        ),
        Point(
            "Any tracked or unignored Markdown file outside `Generated`, `Document`, `Evidence` (its file and the directory named like it), and declared exclusions fails the check by default.",
            more=(
                "Use `EveryFileIsDocument(glob=..., exclude=..., whitelist=...)` to extend the pattern, exclude fixture directories, or whitelist exceptions with a `Decision` or `Debt`.",
                "`EveryTestIsReferenced(glob, unmigrated)` does the same for test files, failing unreferenced tests and test paths outside the declared globs while warning unmigrated prefixes.",
                "`FileLineLimit(globs, ...)` and `DirectoryFileLimit(...)` warn and fail on oversized source files and flat directories unless whitelisted with a `Decision` or `Debt`.",
            ),
            see=connected,
        ),
    ),
)

requirements = Section(
    of=objects,
    summary="Requirements",
    items=(
        Point(
            "A requirement states what the users need, never its status, priority or test results.",
            why="Whether a criterion is met is derived from its tests, and a known defect of the product is a debt.",
        ),
        Point(
            "A criterion names the tests that verify it as `path::name`, or says in `manual` how a person checks it.",
            why="Whether it is met is derived from those, and one with neither is a gap warned in every briefing.",
        ),
        Point(
            "Write a requirement for everyone who uses the product, never for the person directing the session.",
            why="That person may build the product as well as use it, so their words are one user's case, and copied as said they read as a wish rather than a need.",
        ),
        Point(
            "Never model a developer, maintainer or contributor as a user, agent or actor: building and maintaining the product is how it is made, not how it is used.",
            why="Their role sits inside the product's own development, and a requirement written for it describes the project's workings as if they were an outside need.",
            more=(
                "Their need enters as a `Quality` with a measurable target, such as maintainability, and the way the work is done as a `Constraint`.",
                "A guide for work on the project itself hangs on a `Situation` that names the moment, with no role behind it.",
            ),
        ),
        Point(
            "A requirement holds by its reason, never by who stated it.",
            why="Support recorded as who said it is authority, which nobody in a project is.",
            more=(
                "A need is a user's trade-off, so it carries the user's reason, and one an agent inferred is `provisional=True` until a user confirms it.",
                "Every briefing lists a provisional requirement until it is confirmed, and only a provisional criterion may belong to no story yet.",
                "A fact holds by its mechanism or its evidence, in `text` or `evidence`, and who stated it is provenance at most.",
                "Finding the user's words in a session shows that a requirement was not invented, not that it holds.",
            ),
            see=lambda: skill.who_you_are,
        ),
        Point(
            "A requirement rests only on requirements and facts, and a fact only on facts, verified by evidence.",
            why="The architecture and the guides reference both, which is how their wording comes from what the users need.",
            more=(
                "A guide gives a requirement or a fact as a reason: a principle's premise, a point's why, a step's how, or a guide's why prints as its summary.",
            ),
        ),
        Point(
            "A quality requirement answers arc42 chapters 1 and 10 and has no second home in the architecture.",
        ),
        Point(
            "A story needs a criterion, and a top-level feature serves a goal.",
            why="The check fails either one missing.",
        ),
    ),
)

modules = Section(
    of=objects,
    summary="Modules and areas",
    items=(
        Point(
            "A module with a `parent` is a part of it, and one without is an area.",
            why="The briefing lists only areas, so its size does not grow with depth, and `area` walks down one level at a time.",
        ),
        Point(
            "An architecture module is the project's own division of the system, and a list of areas too long to read is a structure to repair rather than a list to group in prose.",
            why=facts.modules_differ,
        ),
        Point(
            "Any other object belongs to the areas of the modules linked to it by a relation other than a trace, one step only.",
            more=(
                "It also belongs to the area of the module owning the file it is defined in, unless that module owns the knowledge package itself, because knowledge about the system is not part of it.",
                "One that touches no module belongs to the whole system, except a requirement or a fact, which `requirements` and `dependents` reach.",
            ),
        ),
        Point(
            "An object that no chain of relations other than traces joins to a module, a module's file or an `anywhere` object fails the check.",
            why="Nothing in the architecture would notice it go stale, and the chain does not pass through requirements or facts, or everything resting on a goal would be joined.",
        ),
        Point(
            "`owns(path)` says how well a module owns a path, by the length of the match.",
            why="`where` and the areas both need it, so a module class that owns no paths leaves its objects to references alone.",
        ),
        Point(
            "`depends_on` names the modules a module needs, and the check fails a dependency on itself, its whole or its part, and a loop.",
            more=(
                "When a part of one whole depends on a part of another, the parts just below their nearest common whole must depend the same way.",
                "Comparing `depends_on` with the real imports is the project's own `check()`.",
            ),
        ),
    ),
)

rendering = Section(
    of=objects,
    summary="Guides and pages",
    items=(
        Point(
            "A guide's, a document's or a rendered file's `when` names the situations it is read in, so when to read it is the requirements' wording, never a second copy.",
            why="A sentence of its own would restate the situation, and the two drift apart.",
            more=(
                "A document may give a sentence until the project's requirements name the situation.",
            ),
        ),
        Point(
            "A `Guide` is read only by agents and printed by `guide <name>`, and a `Page` is a file a framework loads or a person reads.",
            why="Both are composed of `Section` objects whose `of` is the guide, the page, or another section, and whose summary is the heading.",
        ),
        Point(
            "Sections render in the order they were created, and a run of one kind of item forms one block.",
            more=(
                "Sentences form a paragraph, points and questions a list, and steps a numbered list.",
                "A principle renders as a bold claim, its numbered premises, and what follows.",
                "Commands form a code block, a `Code` renders as one fenced block under its own language, and cases, rejected options and measures a table each.",
                "Guides and documents placed among the items form a table with one row per situation, naming everything read in it.",
            ),
        ),
        Point(
            "`see` renders a citation in parentheses: a guide's section as `guide <name>` and its heading, a page's section as its path and heading, a document as its path.",
        ),
        Point(
            "An `Anchor` cites a heading or a bold paragraph opening in a hand-written file, and its check fails when the file no longer has it.",
        ),
        Point(
            "A `Generated` file fails the check when it is missing or differs from its rendering, so edit the objects and run `render`.",
        ),
    ),
)

updating = Section(
    of=objects,
    summary="Changing the meta-code",
    items=(
        Step(
            "Record the change in this skill's requirements and architecture decisions first, then add or update a fixture under `meta/fixtures/`.",
            how="Requirements and decisions state why the behaviour exists, and the fixtures' expected output defines what every language's copy must print.",
        ),
        Step(
            "Run targeted `meta/test <fixture>[/<case>]` (or with `--write` to record new output), and read the diff of the expected files.",
        ),
        Step(
            "Copy it into the projects by `meta/update <project>...`, which overwrites their copy, runs their check, and says what changed.",
            how="A project never patches its copy, because a patched copy drifts from every other project.",
        ),
        Point(
            "`python -m knowledge help` describes every command, from the code that runs it."
        ),
    ),
)
