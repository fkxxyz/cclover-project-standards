from .._meta import Guide, Point, Section, Step
from .. import guides
from ..requirements.features import knowledge_system
from ..requirements import users

objectifying = Guide(
    summary="How a project's briefing is built, its documents become knowledge objects, and existing documents are tidied.",
    when=users.migration,
    title="Building a briefing and turning documents into objects",
    why=(
        users.code_not_prose,
        "So prose maintained by agents grows without bound, and an object's fields with the one-sentence limit are what keep it bounded.",
    ),
    serves=(knowledge_system.shape_shown,),
)

files = Section(
    of=objectifying,
    summary="What becomes a file",
    items=(
        Point(
            "Render a file only for a reader that cannot run a command, a framework loading it by path or a person; an entry file is a `Page`, never a `Document`.",
            why="A file only agents read is a second copy somebody edits by hand, and knowledge written into an entry is outside every query.",
            more=("An entry a framework loads names the command an agent runs next.",),
        ),
    ),
)

building = Section(
    of=objectifying,
    summary="Building a briefing",
    items=(
        "Build one only on the user's instruction.",
        Step(
            "Survey the project read-only.",
            how="Map its languages, parts and boundaries, file placement, verification, entry points, dependency direction, and what each document holds.",
        ),
        Step(
            "Propose the shape before writing anything.",
            how="Name the modules and how each is checked, placements, standards, automated rules, class changes and the first area, because these decide what every later session reads.",
        ),
        Step(
            "Start minimal.",
            how="Copy the meta-code, create the three packages with goals, modules and rules, and reduce `AGENTS.md` to the briefing command and `BRIEFING_RULE`.",
            more=(
                "All prose migrates in that change unless the user decides how to stage it, since a part-migrated project fails its check and a `Debt` exempts nothing.",
            ),
            see=lambda: guides.schema.package,
        ),
        Step(
            "Migrate one area at a time.",
            how="Before generating objects from a body of documents, show the user the objects, their attributes and their references, and retire the area's old navigation.",
            see=lambda: guides.refactoring.regaining_control,
        ),
    ),
)

converting = Section(
    of=objectifying,
    summary="Turning documents into objects",
    items=(
        Point(
            "Only lasting knowledge becomes objects: move the conclusion of an incident or change note to what it concerns and delete the text.",
            why="An object is kept and checked for as long as the project lives.",
        ),
        Point(
            "Headings that recur across a family of documents are the fields of a class the writers already followed, so read one to its end before converting it.",
            why="A section that fits no field is another object or text to delete.",
        ),
        Point(
            "A pointer becomes a reference or an anchor, and what the code, a schema or a command already states is deleted.",
            why="A deleted target then fails the check, and a copy drifts.",
            see=lambda: guides.recording.writing,
        ),
        Point(
            "A sentence over 240 characters holds two claims: split it, never drop its reason.",
            why="Each item must stand alone, so a reader or a check can take one without the others.",
        ),
        Point(
            "Convert one document per change, delete the old file unless a page renders it, and repoint every anchor into it.",
            why="The work can then stop after any change.",
        ),
        Point(
            "Compare the old text with the printed result claim by claim, and list for the user every claim you dropped or reworded.",
            why="What a conversion loses is a judgment they weigh on the result.",
        ),
    ),
)

tidy = Section(
    of=objectifying,
    summary="Tidying documents",
    items=(
        "Tidy on the user's instruction, or a document a report escalated, within the named scope and apart from feature work.",
        Step(
            "List every claim of every document in scope.",
            how="Read each in full, one line per claim with its place, fanning out to sub-agents when there are many.",
        ),
        Step(
            "Test claims against reality where that is cheap.",
            how="Run the commands and resolve the paths and names; the code wins over the text.",
        ),
        Step(
            "Keep, consolidate repeated claims into one source by redesign, drop or leave undecided each claim.",
            how="Drop what is false, derivable or history, and move a conclusion that exists only in a record into its source.",
            see=lambda: guides.recording.what_stays,
        ),
        Step(
            "Account for every claim before you report.",
            how="Report size before and after, what was dropped by reason, and what is undecided as questions answerable without reading the documents.",
        ),
    ),
)
