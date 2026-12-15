from .._meta import Command, Guide, Point, Section, Step
from ..requirements import users
from .. import skill

objects = Guide(
    summary="How the meta-code names, checks and renders knowledge objects, and how the meta-code itself is changed.",
    when=users.knowledge_change,
    title="Writing knowledge objects",
    why=(
        "The meta-code checks what you write, so knowing what it checks saves a failed run.",
        "What an object means and how it lives is `references/briefing.md`; this guide is how it is written.",
    ),
)

package = Section(
    of=objects,
    summary="The package",
    items=(
        Command("knowledge/"),
        Command("  _meta.py           copied from this skill, never edited"),
        Command("  __init__.py        project = Project(name=..., budget=..., check_timeout=...)"),
        Command("  __main__.py        runs the runner, so `python -m knowledge` is what AGENTS.md names"),
        Command("  requirements/      requirements and facts, importing nothing from architecture"),
        Command("  architecture/      one file per kind, and a package when a file grows too large"),
        Point(
            "`Project` holds the title's name, the first layer's budget in estimated tokens, and the seconds the briefing gives each check.",
            why="The default is three seconds, and `check` gives no limit.",
        ),
        Point(
            "Import direction is the layering.",
            why="A file imports only what it references and Python refuses a circular import, so requirements and facts sit below decisions, decisions below modules, and modules below what names them.",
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
            more=("A debt is a cost the structure keeps imposing until someone acts, never the next step of work in progress.",),
            see=lambda: skill.knowledge_born,
        ),
        Point(
            "An object's name is the module-level name it is bound to, such as `architecture.decisions.broker_in_cpp`.",
            why="Objects live in submodules, never in `__init__.py`, and one bound to no name or to two fails the check.",
        ),
        Point(
            "Attributes are constructor parameters.",
            why="A subclass declares its own as annotated fields with no decorator, and a required one has no default, so leaving it out is a `TypeError` at import.",
        ),
        Point(
            "A reference is an attribute holding an object, directly, in a tuple, list or dict, or inside an element, and its class names the field's relation in `relations`.",
            why="The runner finds references by walking attributes and each check reads one by its relation, so a field holding objects with no relation fails the check.",
        ),
        Point(
            "A reference to an object defined later is `lambda: module.name`.",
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
            "`detail()` returns what a reader about to change the governed code needs beyond the summary.",
            why="Only `where` prints it, because the reader holding a path is the one about to change it.",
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
        Point("`COMPOSITION` is a part of its whole, as `parent` and `of`.", why="Areas roll up along it, and it cannot loop."),
        Point("`USE` is a module needing another, as `depends_on`.", why="The layering rules read it."),
        Point(
            "`SATISFY` names the module responsible for a feature, a story or a quality, as `satisfies`.",
            why="Once a project has features, every area satisfies one, and every feature is satisfied directly, through a story or through a sub-feature.",
            more=("Whether it is met is its criteria's tests, so a module satisfies what it is responsible for before it is built.",),
        ),
        Point("`VERIFY` is what shows that something holds, as a fact's `evidence`.", why="A criterion's tests are the same relation, written as paths."),
        Point(
            "`APPLIES_TO` is the situation or the user an object is for, as `when`, a story's `user` and `situation`, and a circumstance's `user`.",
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
        Point("`question` is what an object of the class answers, printed by `types` so the writer reads the purpose first."),
        Point(
            "`chapter` is the arc42 chapter the class answers.",
            why="A chapter with no object fails the check unless a `Document` with `unmigrated` covers it.",
        ),
        Point(
            "A module follows a `Concept` by naming it in `because`, and a `Situation` is where a user comes to the product, not arc42's runtime `Scenario`."
        ),
        Point("`full` prints every object of the class in full in the briefing."),
        Point("`collect` fails an object of the class that nothing references, so it leaves and Git keeps it."),
        Point("`acyclic` fails a cycle of references through objects of such classes."),
        Point(
            "`anywhere` lets an object belong to no module: constraints, strategies, standards, rules, terms, guides, rendered files, documents and anchors.",
            why="They are system-wide by nature, or pointers their own check guards.",
        ),
        Point(
            "`reasoned` names the field holding the reason, and fails an object whose field references no object: `because` on constraints, strategies, concepts, decisions, rules and standards, `when` on guides and rendered files.",
            why="A rule or a choice without a reason is obeyed as authority, and a reason only inferred is a provisional fact, listed until a user confirms it.",
        ),
        Point(
            "A class that describes code inherits `CodeObject`, and the project implements its abstract `check()` before it can create one.",
            why="An architecture module is not a language's module, so how it is checked is the project's choice.",
        ),
        Point(
            "A subclass that sets its own `question` gets its own line in the briefing's types; one that does not is counted under its parent.",
            more=(
                "A project that splits decisions into trade-offs and findings, or debts by what they wait for, subclasses.",
            ),
        ),
        Point(
            "A `Document` registers prose that is not one object, and with `unmigrated` names the arc42 chapters it still holds.",
            why="Every briefing warns for it, counting its files, so the warning shrinks as the files are deleted.",
        ),
        Point(
            "`EveryFileIsDocument(glob)` is a rule the project instantiates, so a new document cannot go unregistered."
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
            "Any other object belongs to the areas of the modules linked to it by a relation other than a trace, one step only.",
            more=(
                "It also belongs to the area of the module owning the file it is defined in, unless that module owns the knowledge package itself.",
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
            more=("A document may give a sentence until the project's requirements name the situation.",),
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
                "Commands form a code block, and cases, rejected options and measures a table each.",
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
            "Make the change in this skill, starting with a fixture under `meta/fixtures/`.",
            how="The fixtures' expected output defines the behaviour, so the fixture says what the change is before the code does.",
        ),
        Step(
            "Run `meta/test`, or `meta/test --write` to record new output, and read the diff of the expected files.",
        ),
        Step(
            "Copy it into the projects by `meta/update <project>...`, which overwrites their copy, runs their check, and says what changed.",
            how="A project never patches its copy, because a patched copy drifts from every other project.",
        ),
        Point("`python -m knowledge help` describes every command, from the code that runs it."),
    ),
)
