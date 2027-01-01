from .._meta import Case, Guide, Point, Section
from ..requirements import users
from ..requirements.features import governance

over_limit = Guide(
    summary="What to do when something an agent reads has outgrown its limit: redesign it from its purpose, and the length follows.",
    when=users.node_over_limit,
    title="Over the limit",
    why=(
        "A limit is there because a reader takes in only so much for one task.",
        "Passing it says that content was added, one occasion at a time, without anyone asking what the whole is for, and the length is only where that shows.",
        "Work aimed at the number therefore repairs nothing: the next addition meets it again.",
    ),
    serves=(governance.written,),
)

redesigning = Section(
    of=over_limit,
    summary="Redesign it",
    items=(
        Point(
            "When your task adds to something that is over its limit, however it is divided, redesigning it is how the task is done.",
            why="Adding one more the way the last ones were added is what brought it here, even where a rule of the project says to, so that rule is part of what you redesign.",
        ),
        Point(
            "Put the text aside, say what its reader must get right with it, and find the few reasons its entries share.",
            why="An entry answers the one occasion that brought it, while a reason also answers the next one.",
        ),
        Point(
            "Write it anew from those reasons, keeping a particular only where the reader could not work it out from them.",
            why="Shortening or merging the old entries keeps the heap, only denser.",
        ),
        Point(
            "When what it describes is itself too much, a module with several jobs or a procedure with too many steps, redesign that first.",
            why="Its description can only be as simple as it is.",
        ),
        Point(
            "Change what made it grow: the next occasion sharpens a reason already there instead of adding an entry.",
            why="Otherwise the same habit fills the new version too.",
        ),
        Point(
            "Try it on a reader: an agent with only the new text does a real task right.",
            why="A passing check shows the length and nothing about whether it works.",
        ),
    ),
)

not_a_repair = Section(
    of=over_limit,
    summary="What only hides it",
    items=(
        Point(
            "Everything one task needs counts as one text, however many sections, guides, pages, files or commands it is spread over.",
            why="The reader needs just as much, in more steps and with parts to miss, and the sign that something is wrong is gone, which is worse than being over.",
        ),
        Point(
            "Separate two things only when they are two: a reader of one never needs the other, and its name alone says so.",
            why="Then the reader truly reads less, which is what the limit is for.",
        ),
        Point(
            "When it has been redesigned and still does not fit, show the user what is left and why it is needed.",
            why="Raising the limit, or measuring something else, is theirs to decide.",
        ),
    ),
)

by_node = Section(
    of=over_limit,
    summary="Where the cause usually lies",
    items=(
        Case(
            when="A module, or a file named by many rules",
            do="It has more than one job: divide the code by responsibility, and let each rule follow the part it binds",
        ),
        Case(
            when="A requirement, a decision or a rule",
            do="It states several things: give each its own object, and each rule the one it rests on",
        ),
        Case(
            when="A listing, or a group of classes",
            do="Its file mixes topics: divide the file by what its objects are about, since the file names are the groups",
        ),
        Case(
            when="The briefing",
            do="It holds what only some tasks need: a standard of one moment belongs to that moment's guide",
        ),
        Case(
            when="A group whose name ends in a number",
            do="It was cut by size: name it for what its members share, and where they share nothing, redesign it",
        ),
    ),
)
