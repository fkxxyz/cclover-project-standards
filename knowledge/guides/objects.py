from .._meta import Guide, Point, Question, Section
from ..requirements.features import governance
from ..requirements import product, users
from .. import guides, skill

objects = Guide(
    summary="How knowledge objects, requirements, modules and the briefing work, and how to write and maintain them.",
    when=users.knowledge_change,
    title="Knowledge objects and the briefing",
    why=(
        users.search_reflex,
        "So what every session needs arrives from one command, printed from checked objects and measured against the node limit on every run.",
        "Knowing what the model checks and queries saves rework when editing knowledge.",
    ),
    serves=(governance.in_same_change,),
)

every_fact = Section(
    of=objects,
    summary="Every fact belongs to an object",
    items=(
        Point(
            "Nothing architectural or repository-governing lives outside an object: every module, actor, machine role, constraint, practice, decision, evidence, debt, requirement, standard, placement and rule is one.",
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
            why="A reference is a variable and a required attribute is a constructor parameter, so a deleted premise or missing field fails at import and renames use editor refactoring.",
        ),
        Point(
            "A reason is a reference to its premises, and prose holds only what structure cannot say: the weighing, the mechanism, or the intent.",
            why="A module names what shapes it, a decision its premises and options, and a rule or constraint what it serves; prose stays in `text` or in a `Document` the object points to.",
            see=lambda: guides.schema.classes,
        ),
        Point(
            "A rule or choice names the criterion or measurable quality it keeps true, and says in `why` how that would fail without it only where a reader would otherwise think the rule wrong.",
            why="A broad goal or story fits any rule, so a reader given one cannot judge whether a change still meets it.",
            more=(
                "Where no criterion or quality fits, add one and have the user confirm it, or delete the rule.",
                "A rule is one instruction in one sentence, not a description of the implementation the code already shows.",
                "Before a rule says never, only or all, check what the code and requirements still allow and say it in the rule.",
                "When shortening an existing rule, check every boundary of the old text survives.",
            ),
        ),
        Point(
            "When the requirements no longer fit one page, group them into topics by the kind of change that must read them, and hold a requirement in every topic where such a change could break it.",
            why="A session that knows no file yet reads the topics its change touches, so what a topic leaves out is broken unseen, while repeating a sentence across topics costs little.",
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
    summary="Should a claim be an object or prose, and how to find candidates",
    opens="you decide whether a claim should be an object or stay prose",
    items=(
        Point(
            "Make a claim an object or an attribute instead of prose when you need any of four things.",
            why=product.drifting_prose,
            more=(
                "A check: required attributes, types, imports, and `check()` catch missing or wrong statements automatically.",
                "A query: `area`, `list`, and `dependents` return objects by what a reader chooses by instead of searches.",
                "One source: shared facts live in one referenced object so changes happen once and find every dependent.",
                "A node others can reference: modules, decisions, debts, and scenarios cite it, so changed premises trace dependents and unused rules fail.",
            ),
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
    summary="What belongs in the opening briefing and what in a query",
    opens="you change what the briefing prints or where a fact is queried from",
    items=(
        Point(
            "The first layer is the briefing from the command `AGENTS.md` names: goals and standards as sentences, areas, agent guides, the requirement topics to read before a design, how to ask further, and its health.",
            why="It never lists objects, because objects multiply and every session would pay for all of them.",
            more=(
                "Areas lists each top-level module with its responsibility, and `types` prints classes and their questions on demand.",
            ),
            see=lambda: modules,
        ),
        Point(
            "A line belongs in the first layer only if it changes the next choice of nearly every session and the session could not guess it.",
            why="Every session pays for every line, so what one query or a guess from a name reaches belongs to the query.",
            more=(
                "Only goals and standards print in full; a rule that only some areas need is a `Concept` reached through those areas, not a `Standard`.",
            ),
        ),
        Point(
            "The second layer queries `requirements`, `governance [kind]`, `area <module> [guide|Class]`, `list <Class>`, `where <path>` for edit bounds, and `show <name>` for full fields.",
            why="Deeper material such as a debt's mechanism or a decision's evidence is fetched on demand with `show <name>` rather than loaded into every `where` call.",
            more=(
                "Write a summary as a line a reader chooses by: what the module is responsible for, or what the rule requires.",
            ),
        ),
    ),
)

lifecycles = Section(
    of=objects,
    summary="When to delete or re-judge a knowledge object",
    opens="an object may be leaving, or a premise's meaning changes",
    items=(
        Point(
            "Collected classes leave when nothing references them, and Git keeps them.",
            why="A decision, concept, constraint or strategy lives because something rests on it, so restructuring removes what no longer applies without anyone judging it stale.",
            more=(
                "`types` marks each collected class, and `check` fails an unreferenced instance so it leaves in the change that orphaned it.",
            ),
        ),
        Point(
            "Debts reference what they concern and carry the condition that makes them worth paying.",
            more=(
                "Delete a debt once paid; `list debt` is the sole overview.",
                "A debt records an accepted cost and exempts nothing, so no check passes on it.",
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

writing = Section(
    of=objects,
    summary="Writing an object",
    items=(
        Point(
            "An object's name is the module-level variable it is bound to, such as `architecture.decisions.broker_in_cpp`.",
            why="Objects live in submodules, never in `__init__.py` or `main.ts`, and one bound to no name or to two fails the check.",
        ),
        Point(
            "References are attributes holding objects (directly, in tuples, lists, dicts, or elements), using `lambda: module.name` in Python or `() => module.name` in TypeScript for objects defined later.",
            why="Lazy references resolve after every module loads so guides can cite each other without import cycles, and unresolved references fail the check.",
        ),
        Point(
            "Every string is one sentence: no line break, at most 240 characters, no second sentence.",
            why="A field that needs several holds a tuple of them, and the limit fails the check rather than warning.",
        ),
        Point(
            "Give each dependent the specific reason it rests on rather than a catch-all.",
            why="A reason cited past `Project.reason_limit` warns that it is probably several dimensions, and naming a refined goal or quality fails until dependents name its `Quality(refines=...)` part.",
            more=(
                "An object may name both the goal it serves and a decision it builds on, while a `Constraint` limits design choices rather than describing how work is done.",
            ),
        ),
        Point(
            "Keep each module's node within 6000 characters, putting only edit-time constraints in `binding()` and leaving full records to `show <name>`.",
            why="When a node exceeds the limit, `check` fails, names the largest nodes and `guide over_limit`; classes set `cascades = False` to be counted rather than listed as rules.",
            see=lambda: guides.schema.package,
        ),
    ),
)

requirements = Section(
    of=objects,
    summary="Requirements",
    opens="you write or change a requirement",
    items=(
        Point(
            "A requirement states what users need, never its status, priority, or test results.",
            why="Whether a criterion is met is derived from `tests` (`path::name`) or `manual`—one with neither fails the check—and a known product defect is a `Debt`.",
            more=(
                "A `Quality` with no measurable target fails the check, unless another quality refines it and its parts carry the targets.",
            ),
        ),
        Point(
            "Write requirements for everyone who uses the product, never for the person directing the session or for those who build or maintain it.",
            why="Builders and maintainers sit inside development rather than across the product boundary, and copying one session's words records a wish rather than a user need.",
            more=(
                "Developer and maintainer needs enter as a `Quality` with a measurable target, how work is done as a `Constraint`, and work moments as a `Situation` with no role behind it.",
                "When a user is an agent, record in a `Circumstance` how it consumes the product (what it reads, what it remembers, how it takes a flag or an error), because a missing record leaves the guess about its reader to each designer.",
            ),
        ),
        Point(
            "Requirements carry the user's reason, and facts hold by mechanism or `evidence`.",
            more=(
                "Mark an agent-inferred requirement `provisional=True` so the check fails until the user confirms it, and give every criterion the story it observes.",
                "Finding the user's words in a session shows provenance rather than proof that a claim still holds.",
            ),
            see=(lambda: skill.who_you_are, lambda: guides.recording.what_stays),
        ),
        Point(
            "What this skill requires of every project is already that project's requirement: the built-in `control.*` qualities (`list Quality`).",
            why="Staying under control is every project's non-functional need, so restating it or asking the user to confirm it repeats one question in every project.",
            more=(
                "A rule, standard or choice about keeping the project sound rests on the part it protects, since naming the refined root fails.",
            ),
        ),
        Point(
            "Requirements rest only on requirements and facts, and facts only on facts.",
            why="Architecture and guides reference requirements and facts downward so their wording derives from user needs.",
            more=(
                "A `Quality` answers arc42 chapters 1 and 10 with no second home in architecture; a story needs a criterion, and a top-level feature serves a goal.",
                "A guide citing a requirement or fact in a premise, `why`, or `how` prints its summary directly.",
            ),
        ),
    ),
)

modules = Section(
    of=objects,
    summary="Modules and areas",
    opens="you add a module, a part, or a dependency between modules",
    items=(
        Point(
            "A module with a `parent` is a part of it, and one without is an area.",
            why="The briefing lists only areas so its size stays bounded; an area list too long to read is a structure to repair rather than a list to group in prose.",
        ),
        Point(
            "An object belongs to the areas of modules linked to it by non-trace relations (one step) and to the module owning its file, unless that module owns the knowledge package itself.",
            why="Objects with no non-trace chain to a module, a module's file, or an `anywhere` object fail the check so nothing drifts unseen; chains do not pass through requirements or facts.",
            more=(
                "An architectural object touching no module belongs to `(whole system)`, whereas requirements and facts are reached by `requirements` and governance objects (`Standard`, `Placement`, `Rule`, `Generated`, `Document`) by `governance`.",
            ),
        ),
        Point(
            "Declare module dependencies in `depends_on`; self-dependencies, ancestor/descendant links, and cycles fail the check.",
            more=(
                "When a part of one whole depends on a part of another, the parts just below their nearest common whole must depend the same way; comparing `depends_on` with real imports is the project's `check()`.",
            ),
            see=lambda: guides.schema.connected,
        ),
        Point(
            "Attach developer guide sections directly to a `Module` (`Section(of=module)`) citing real files, directories or symbols with `Source`.",
            why="A module over 20 recursive non-generated files fails the check without a code-checked guide unless whitelisted in `EveryLargeModuleHasGuide` with a `Decision`.",
        ),
    ),
)
