from .._meta import Guide, Point, Section
from ..requirements.features import engineering
from ..requirements import users

irreversible = Guide(
    summary="Safeguards before, during, and after an operation that cannot be undone.",
    when=users.irreversible,
    title="Irreversible operations",
    why=(
        "Such an operation has one undo: the backup made first, because a mistake found afterwards costs what it destroyed and the user pays.",
        "Most of the work is therefore before the operation, so that it changes exactly what it was meant to and you can show both halves: what is gone, and that what must stay is identical.",
    ),
    serves=(engineering.backup_and_invariant, engineering.health_baseline),
)

boundaries = Section(
    of=irreversible,
    summary="Boundaries",
    items=(
        Point(
            "Name the invariant and a cheap comparison before and after: a tree hash for a history rewrite, row counts and a checksum for a migration, or the rendered configuration for a deploy.",
            why='Without one, "it worked" is a belief.',
        ),
        Point(
            "Before changing a running system, read its health from what it promises and report a fault already there before you change anything.",
            why="Without a baseline you cannot tell a fault you found from one you made, and restarting a system that is already failing buries when it began.",
            more=(
                "A port that answers or a process that is up proves only liveness, so read the system's own account of what it should be doing, such as workers running, positions protected and nothing waiting on a person.",
                "Read it again after the change: it may stay as it was or improve, and anything worse is yours to report first.",
                "Keep what a restart destroys, such as the old process's logs, because the cause of a crash lives only there.",
            ),
        ),
        Point(
            "Verify the backup before the operation, and record where it is.",
            why="It is the only undo.",
        ),
        Point(
            "Set other writers' work aside, neither sweeping it along nor discarding it.",
            why="Uncommitted work of other sessions is not yours.",
        ),
        Point(
            "Publish last, after the result is checked from a fresh copy.",
            more=(
                "Before a force-push, confirm the remote holds nothing your copy lacks.",
            ),
        ),
        Point("A go-ahead covers the operation it names, not a neighbouring one."),
        Point(
            "A conversion script is a tool, not a method.",
            why="It runs once outside the tree and is deleted after, with the record keeping the inputs, the invariant, and the numbers; one that runs again is guidance.",
        ),
        Point(
            "Say what stays out of reach: what the remote keeps, or deployed artefacts that carry old identifiers."
        ),
        Point(
            "Default order, replaceable by a safer path: freeze, baseline health, invariant, backup, run, compare and scan, publish, report.",
        ),
        Point(
            "Tool quirks belong in the project's own runbook.",
            why="They change with the tool.",
        ),
    ),
)
