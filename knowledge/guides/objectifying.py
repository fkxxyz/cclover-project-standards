from .._meta import Case, Guide, Measure, Point, Section, Step
from . import anchors, documents

objectifying = Guide(
    summary="Read before turning a document into knowledge objects, and before migrating the next one.",
    title="Turning documents into objects",
    path="references/objectifying.md",
    why=(
        "Prose maintained by agents grows without bound, and an object's fields with the one-sentence limit are what keep it bounded.",
        "A conversion done by one method gives every document the same shape, whoever converts it.",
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
        Case(
            when="A document only people read: the README, and what it links because it cannot hold it",
            do="Keep it as prose",
        ),
        Case(when="Anything else tracked in the repository", do="Turn it into objects, and render any file an agent or a framework must read"),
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
            see=anchors.every_fact,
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
    items=(
        "Classify every sentence by what it says, and write it as what that kind becomes.",
        Case(when="A claim and the reason a reader can check it by", do="A `Point`"),
        Case(when="An action whose order matters", do="A `Step`"),
        Case(when="What to do in one situation", do="A `Case`"),
        Case(when="A question the reader answers about their own work", do="A `Question`"),
        Case(when="An option that was weighed and not taken", do="A `Rejected`"),
        Case(when="A measured value", do="A `Measure`, with its unit and method"),
        Case(when="Context a reader needs before the rest", do="A plain sentence"),
        Case(when="A known gap, a limitation, or work left for later", do="A debt object"),
        Case(when="The meaning of a word", do="A term object"),
        Case(when="A pointer to another fact", do="A reference to the object that holds it"),
        Case(when="What the code, a schema, or a command already states", do="Nothing: delete it"),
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
        ),
        Point(
            "A reference to an object defined later is `lambda: module.name`.",
            why="Two guides that cite each other would otherwise be a circular import.",
            see=documents.meta_design,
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
        Point("Delete what restates the code.", why="It drifts from the code and buries what only knowledge can say."),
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
    items=(
        Step("Render the file and run the check.", how="The check must be clean before anything is compared."),
        Step(
            "Compare the old file with the rendered one, claim by claim.",
            how="Each old claim is kept, merged into another object, or dropped with a reason.",
        ),
        Step(
            "List for the user every claim you dropped or reworded.",
            how="What a conversion loses is a judgment, and the user weighs it on the rendered result.",
        ),
        Point(
            "How much a document shrinks depends on how bloated it was.",
            why="The limit first changes the structure, so a dense document that barely shrinks is not a failed conversion.",
        ),
        Measure("Size of `references/reporting.md`, converted", "8.8 to 8.1", unit="KB", method="Bytes before and after, a document that was already dense"),
    ),
)

finish = Section(
    of=objectifying,
    summary="Finish one document before the next",
    items=(
        Step("Convert one document per change.", how="Each change can be stopped after, and a reviewer sees one conversion at a time."),
        Step("Delete the document object that registered the file."),
        Step("Replace every anchor into the file with a reference to the section that now holds it."),
        Step("Run the check until it is clean, then commit."),
    ),
)
