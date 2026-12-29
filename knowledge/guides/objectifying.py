from .._meta import Case, Guide, Measure, Point, Section, Step
from .. import guides, skill
from ..requirements.features import knowledge_system
from ..requirements import users
from . import objects, recording, reporting

objectifying = Guide(
    summary="How a project's briefing is built, its documents become knowledge objects one area at a time, and existing documents are tidied.",
    when=users.migration,
    title="Building a briefing and turning documents into objects",
    why=(
        users.code_not_prose,
        "So prose maintained by agents grows without bound, and an object's fields with the one-sentence limit are what keep it bounded.",
        "A conversion done by one method gives every document the same shape, whoever converts it.",
    ),
    serves=(knowledge_system.shape_shown,),
)

building = Section(
    of=objectifying,
    summary="Building a briefing",
    opens="the project has no briefing yet, or its briefing is being rebuilt",
    items=(
        Point(
            "Building a briefing is a migration, done only on the user's instruction.",
            see=lambda: skill.briefing,
        ),
        Step(
            "Survey the project read-only.",
            how="Map its languages, parts and boundaries, file placement conventions, verification workflow, entry points, dependency direction, and documents with what each holds.",
        ),
        Step(
            "Propose the shape to the user before writing anything.",
            how="Name the architecture modules and how each kind is checked, the repository placement rules, engineering and knowledge-maintenance standards, automated rules, class changes, and the first area to migrate.",
            more=(
                "These decide what every later session reads, so they are the user's to confirm.",
            ),
        ),
        Step(
            "Start minimal.",
            how="Copy the meta-code, create `requirements/`, `architecture/` and `governance/` with goals, constraints, modules, placements, workflow and maintenance standards, and reduce `AGENTS.md` to the briefing command and `BRIEFING_RULE`.",
            more=(
                "Objectifying an existing project migrates all its prose in that change, or the user decides how to stage it, since a `Debt` records an accepted cost and exempts nothing and a part-migrated project fails its check.",
                "Every tracked or unignored Markdown file outside `Generated` fails by default, so a hand-written `Document` or whitelist pattern needs a `Decision` saying why it stays prose, and a `Document` fails until its `Decision` is its own.",
                "Every code file no entry reaches fails too, so declare in `Module.entries` only what something really loads and delete the rest.",
                "A top-level path no module owns fails too; add `FileLineLimit` and `DirectoryFileLimit` rules alongside `Placement` objects so layout and sizes cannot drift as sessions add code.",
            ),
            see=lambda: guides.schema.package,
        ),
        Step(
            "Migrate one area at a time.",
            how="Before generating objects from a body of similar documents, show the user the objects, their attributes and types, and their references with direction that the four questions found.",
            more=(
                "Then turn the area's documents into objects, cutting what restates the code, and retire the old navigation for that area.",
                "Each area is complete on its own, while the check fails until the last area is converted, and the next is chosen on the user's instruction.",
            ),
            see=(
                objects.what_an_object_buys,
                lambda: guides.coding.design_before_code,
                lambda: guides.refactoring.regaining_control,
            ),
        ),
        Point(
            "Whether the briefing works shows in the locating cost each later report states.",
            see=lambda: reporting.reporting,
        ),
    ),
)

worth = Section(
    of=objectifying,
    summary="Decide what is worth an object",
    items=(
        Point(
            "Only long-term knowledge becomes objects.",
            why="An object is kept and checked for as long as the project lives, so what will not be read again only costs.",
        ),
        Case(
            when="An incident analysis, a history section, or a note added later about what changed",
            do="Move the conclusion that still holds into the object it concerns, then delete the text; Git keeps it",
        ),
        Case(when="Anything else tracked in the repository", do="Turn it into objects"),
    ),
)

files = Section(
    of=objectifying,
    summary="Decide what becomes a file",
    items=(
        "Who reads the text decides it, and there are only two answers.",
        Point(
            "Render a file only for a reader that cannot run a command: a framework that loads it by its path, or a person.",
            why="Such a file is a `Page`, tracked in the repository, and the check fails when it differs from its objects.",
        ),
        Point(
            "Render nothing that only agents read.",
            why="An agent runs `python -m knowledge guide <name>`, and a file beside the objects is a second copy that someone edits by hand.",
        ),
        Point(
            "An entry file such as `AGENTS.md`, `SKILL.md` or `README.md` is a `Page`, never a `Document`, and one a framework loads names the command an agent runs next.",
            why="Knowledge written into an entry is outside every query of the briefing.",
        ),
    ),
)

schema = Section(
    of=objectifying,
    summary="Find the schema the documents already have",
    items=(
        Step(
            "Count the section headings across the documents of one family.",
            how="Headings that recur across many documents are the fields of a class the writers already followed without a mechanism.",
        ),
        Step(
            "Use a standard class first, and the project's existing classes next.",
            how="Create a subclass only when at least two instances share its fields or a rule applies to all of them.",
            see=objects.every_fact,
        ),
        Step(
            "Read one document of the family to its end before converting it.",
            how="Its recurring sections map to fields; a section that fits no field is either another object or text to delete.",
        ),
    ),
)

elements = Section(
    of=objectifying,
    summary="Turn each sentence into an element",
    opens="a document's sentences are being converted into elements",
    items=(
        "Classify every sentence by what it says, and write it as what that kind becomes.",
        Case(when="A claim and the reason a reader can check it by", do="A `Point`"),
        Case(when="An action whose order matters", do="A `Step`"),
        Case(when="What to do in one situation", do="A `Case`"),
        Case(
            when="A question the reader answers about their own work", do="A `Question`"
        ),
        Case(when="An option that was weighed and not taken", do="A `Rejected`"),
        Case(when="A measured value", do="A `Measure`, with its unit and method"),
        Case(
            when="A command of the project that the reader runs",
            do="A `Command` object of the module that provides it, placed or cited where it was written",
            see=lambda: guides.schema.connected,
        ),
        Case(
            when="A block of code in its own language, which the reader runs or reads",
            do="A `Code`, with its language and its lines; shell that is no command of the project is `bash`",
        ),
        Case(
            when="A list of what to read when",
            do="The guides and documents themselves, placed among the items",
        ),
        Case(when="Context a reader needs before the rest", do="A plain sentence"),
        Case(
            when="A known cost carried until someone acts, a limitation or work left for later",
            do="A debt object, which records the cost and exempts nothing",
        ),
        Case(when="The meaning of a word", do="A term object"),
        Case(
            when="A pointer to another fact",
            do="A reference to the object that holds it",
        ),
        Case(
            when="What the code, a schema, or a command already states",
            do="Nothing: delete it",
        ),
        Point(
            "A sentence that does not fit 240 characters holds two claims.",
            why="Split it into two items, and never shorten it by dropping its reason.",
        ),
        Point(
            "A field holding a tuple of sentences is a list, not a paragraph in pieces.",
            why="Each item must stand alone, so a reader or a check can take one without the others.",
        ),
    ),
)

references = Section(
    of=objectifying,
    summary="Write the references",
    items=(
        Point(
            "A link, or prose that says see another place, becomes a reference to the object there.",
            why="A deleted target then fails the import or the check, where a link only goes dead.",
            see=objects.writing,
        ),
        Point(
            "A place in a hand-written file is an anchor.",
            why="Its check fails when the heading or the bold opening it names is renamed.",
        ),
        Point(
            "A document not yet converted is cited by an anchor into it.",
            why="When it is converted, each anchor into it is replaced by a reference to its section.",
        ),
    ),
)

delete = Section(
    of=objectifying,
    summary="Delete what an object does not need",
    items=(
        Point(
            "Delete what restates the code.",
            why="It drifts from the code and buries what only knowledge can say.",
        ),
        Point(
            "Delete an introduction that lists what the document covers.",
            why="The rendered headings already say it.",
        ),
        Point(
            "Merge a fact split between an object and a file into the object.",
            why="An option named in an object and rejected in a file is one fact in two homes, and the file's half is the one that drifts.",
        ),
    ),
)

account = Section(
    of=objectifying,
    summary="Render, and account for every claim",
    opens="a document is rendered from its objects and its claims are accounted for",
    items=(
        Step(
            "Print the guide, or render the page, and run the check.",
            how="The check must be clean before anything is compared.",
        ),
        Step(
            "Compare the old file with the printed guide or the rendered page, claim by claim.",
            how="Each old claim is kept, merged into another object, or dropped with a reason.",
        ),
        Step(
            "List for the user every claim you dropped or reworded.",
            how="What a conversion loses is a judgment, and the user weighs it on the printed result.",
        ),
        Point(
            "How much a document shrinks depends on how bloated it was.",
            why="The limit first changes the structure, so a dense document that barely shrinks is not a failed conversion.",
        ),
        Measure(
            "Size of the guide `reporting`, converted",
            "8.8 to 8.1",
            unit="KB",
            method="Bytes of the old file and of the printed guide, a document already dense",
        ),
    ),
)

finish = Section(
    of=objectifying,
    summary="Finish one document before the next",
    items=(
        Step(
            "Convert one document per change.",
            how="Each change can be stopped after, and a reviewer sees one conversion at a time.",
        ),
        Step(
            "Delete the old file, unless a page now renders it, and the document object that registered it."
        ),
        Step(
            "Replace every anchor into the file with a reference to the section that now holds it.",
            how="A hand-written file that named it names the guide instead, as `guide <name>`.",
        ),
        Step("Run the check until it is clean, then commit."),
    ),
)

tidy = Section(
    of=objectifying,
    summary="Tidying documents",
    opens="a migrated document is tidied or retired",
    items=(
        Point(
            "Run a tidy when the user instructs it or a report escalated a document, staying within the scope the user named and committing apart from feature work.",
            why="The instruction is the authorization, and mixing tidying with feature work hides both diffs.",
        ),
        Step(
            "Inventory every document in scope.",
            how="Read each in full and list its claims, one line each with location, fanning out across subagents and merging when there are many.",
        ),
        Step(
            "Test claims against reality where cheap: commands, paths, names and behaviour.",
            how="The code wins over the text.",
        ),
        Step(
            "Classify every claim as keep, merge, drop or undecided, and rewrite each kind by its rule.",
            how="Drop what is false, derivable, narrative history or has no decision value, and delete descriptions of gone things rather than rewriting them in the past tense.",
            more=(
                "For current truth, check derivability after each cut, rewrite as current state organized by what a reader is doing, and promote conclusions that exist only in a record up into their source.",
                "Split a document only when a representative task reads all of it and needs little; size alone decides nothing.",
                "For dated records, do not restate them as current state: mark corrections, fix links, and delete records that have met their exit.",
                "For guidance, run what it says and correct or delete what fails.",
                "For routes, run `python -m knowledge check` and register, merge or delete each unregistered document.",
            ),
            see=(recording.what_stays, recording.records),
        ),
        Step(
            "Verify that every inventoried claim is kept, merged or dropped under a named reason, and that links, paths and routes resolve.",
            see=account,
        ),
        Step(
            "Report size before and after, what was dropped by reason, and undecided conflicts phrased as questions the user can answer without reading the documents.",
        ),
    ),
)
