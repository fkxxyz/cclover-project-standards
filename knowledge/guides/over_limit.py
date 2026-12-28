from .._meta import Case, Guide, Point, Section
from ..requirements import users
from ..requirements.features import governance

over_limit = Guide(
    summary="How to split a node that is over the size limit, so that its reader can still choose a branch.",
    when=users.node_over_limit,
    title="A node is over the limit",
    why=(
        "Every view states its own conclusion and one line per child, so a node over the limit means knowledge is lying flat.",
        "The cheapest way past the check is to cut at a size, which leaves the reader opening every part to find anything.",
    ),
    serves=(governance.written,),
)

splitting = Section(
    of=over_limit,
    summary="What makes a split good",
    items=(
        Point(
            "Split by meaning, so that a reader decides from a group's name alone whether to open it.",
            why="A group that has to be opened to be judged is the flat list again with one more step.",
        ),
        Point(
            "Use an axis the content already has: what it is for, who needs it, when it is needed, or what it changes.",
        ),
        Point(
            "When no axis fits, merge what repeats and move what does not belong before splitting the rest.",
        ),
        Point(
            "Never pass the check by cutting at a size: no first and second part, no numbered group, no raised limit and no lost content.",
            why="Each keeps the structure missing and removes the signal that asked for it.",
        ),
        Point(
            "Open the split node as a reader with a task would, because a split that passes can still make them open every child.",
        ),
        Point(
            "Moving an object between files renames it, so update what refers to it in the same change.",
        ),
    ),
)

by_kind = Section(
    of=over_limit,
    summary="By what is over",
    items=(
        Case(
            when="A module node",
            do="Give the module parts by responsibility, group the parts when their lines alone are too long, and move each rule or satisfied feature down to the parts that need it",
        ),
        Case(
            when="A `where` node",
            do="Split the file by what it does and move each rule naming it to the module that owns it, so one file is named by fewer rules",
        ),
        Case(
            when="A requirement opened from a module",
            do="It carries several dimensions, so refine it into narrower requirements and move each rule to the one it rests on",
        ),
        Case(
            when="A listing of a class or of what rests on an object",
            do="Split the knowledge file the group comes from into files by topic, because the file names are the groups",
        ),
        Case(
            when="A guide or a section",
            do="Split it by the situation that needs each part, give each an `opens` saying when, and leave unfolded only what every reader of the guide needs",
        ),
        Case(
            when="One object in full, or one of its fields",
            do="A decision records one choice and a rule states one requirement, so split it into the ones it holds",
        ),
        Case(
            when="The briefing",
            do="Keep a standard only when it applies whatever the task, move one of a single moment into that moment's guide, and merge those that overlap",
        ),
        Case(
            when="A group of classes in `types`",
            do="Define the classes in files by what they describe",
        ),
        Case(
            when="A group name ends in a sequence number",
            do="Rename it for what its members share, and where they share nothing, split them by what each is about",
        ),
    ),
)
