from .._meta import Code, Guide, Point, Section
from ..requirements.features import knowledge_system
from ..requirements import facts, users
from .. import guides

schema = Guide(
    summary="How to lay out a knowledge package, connect it to the code, and define classes, guides and pages.",
    when=users.knowledge_schema,
    title="Knowledge schema, rules, and rendering",
    why=(
        "The meta-code enforces class contracts, relations, code checks and rendering, so knowing its hooks prevents failed runs and duplicated checks.",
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
                "  requirements/        requirements and facts",
                "  architecture/        software architecture objects",
                "  governance/          standards, placements, rules and managed file definitions",
            ),
        ),
        Point(
            "Imports run one way, requirements under architecture under governance, and what would survive a change of repository layout or knowledge tooling is architecture.",
            why="A premise that rests on what depends on it cannot be judged on its own.",
        ),
    ),
)

connected = Section(
    of=schema,
    summary="Staying connected to the code",
    items=(
        Point(
            "Every object that describes code checks itself against the code in the gate, and what code states is derived rather than written.",
            why="You can edit code without touching an object, and nothing in prose notices.",
            more=(
                "Subclass `CodeObject` and implement `check()` by what the language offers: directories and imports, entry and compiler, or build target.",
                "A `Module` implements `owns(path)`, returning the match length, so files map to modules, its `check()` compares `depends_on` with real imports, and `entry_files` names files loaded by name.",
            ),
            see=lambda: guides.verification.layers,
        ),
        Point(
            "Every command an agent is told to run is a `Command` instance naming its module in `of` and its `line`, placeholders written `<name>`.",
            why=facts.modules_differ,
            more=(
                "A guide places it or cites it with `see` instead of writing the command, and one that none cites fails.",
                "Use `HelpCommand` only for a program whose `--help` prints and does nothing else, and otherwise subclass `Command` with a `check()`.",
            ),
        ),
        Point(
            "Whatever has no owner fails: a Markdown file, a top-level path, and a code file no entry reaches.",
            why="What nothing owns is read and kept by sessions that cannot tell whether it is alive.",
            more=(
                "Entries are the knowledge package, files a `Command` line or a test names, and `Module.entries` globs for what a framework or tool loads by name.",
                "Only Python, TypeScript, JavaScript and shell are followed, and an unused function goes unnoticed, so a pass does not prove code is used.",
            ),
        ),
        Point(
            "A whole-project invariant is a `Rule` subclass with its `because`; built-in rules take only parameters and reasoned exceptions.",
            why="A gap that only warns looks finished, so what a requirement forbids fails, and `warn()` is only for what breaks none yet.",
            more=(
                "Declare `FileLineLimit`, `DirectoryFileLimit` and `EveryTestIsReferenced(glob)`, and cover each `GovernanceKind`: `layout`, `workflow`, `knowledge`.",
                "A module over 20 files needs `Section(of=module)` guide sections that cite its code with `Source`.",
            ),
        ),
    ),
)

classes = Section(
    of=schema,
    summary="Defining classes",
    items=(
        "`types` prints every class and element with its question, flags, fields and relations, so read it before extending one.",
        Point(
            "Declare a subclass's fields as annotated attributes without a decorator, or `new Class({...})` in TypeScript; a field without a default is required.",
            why="A required field fails at import instead of staying empty.",
            more=(
                "Set `question` to give it a line in `types`, and `cascades = False` to count its objects rather than list them as rules.",
                "`reasoned` names the field that must reference an object, and on a `grounded` class it must lead to a confirmed requirement.",
                "Refer to an object defined later as `lambda: module.name` (`() => module.name` in TypeScript), so objects can cite each other.",
                "Override `tag()` to show a field on query lines, `binding()` for edit-time constraints and `entry()` for the compact rule output.",
            ),
        ),
        Point(
            "Record in `governance/`, in the same change, how to edit, extend and render any class, rule, placement or page you add.",
            why="Otherwise a later session edits the rendered file by hand or misplaces the object.",
        ),
    ),
)

rendering = Section(
    of=schema,
    summary="Guides and pages",
    items=(
        Point(
            "A `Guide` is read only by agents (`guide <name>`), and a `Page` renders a tracked file; both are built from `Section` objects.",
            why="An agent reaches only what a guide takes it through, so each of its stories is named in the `serves` of one.",
            see=lambda: guides.objectifying.files,
        ),
        Point(
            "A guide is one text read whole at one moment: each moment has one guide, and a guide over the limit is redesigned.",
            why="What one task needs counts as one text, however it is divided.",
            see=lambda: guides.over_limit.over_limit,
        ),
        Point(
            "Write a `Situation` in facts its reader can see, in words they already know, as wide as the content's use.",
            why="A trigger that names the judgment the guide teaches is matched by nobody who has not read it.",
        ),
    ),
)
