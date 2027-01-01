"""Decisions on commands, runtime state, records and the shape of the meta-code's classes."""

from ..._meta import Decision, Rejected, control
from ...requirements import facts
from ...requirements.features import engineering
from ...requirements.features import governance
from ...requirements.features import knowledge_system
from .. import constraints

F = "meta/fixtures/"

commands_beside_code = Decision(
    summary="Each command's usage and one-sentence description are registered beside its code, and `help` prints them.",
    because=(control.knowledge_true,),
    options=(
        Rejected(
            "A table of commands in the guide",
            why="A table in a guide is a copy that a change to a command forgets.",
        ),
    ),
    why="A table in a guide is a copy that a change to a command forgets, while a registration beside the code changes with it.",
    text=("A table beside the code is a copy that a change to a command forgets.",),
    tests=(F + "clean/expected/help.txt", F + "clean/expected/unknown.txt"),
)

commands_are_objects = Decision(
    summary="A project command is a `Command` object of the module that provides it, and knowledge that writes a command differently fails the check.",
    because=(knowledge_system.commands_owned, knowledge_system.commands_current),
    options=(
        Rejected(
            "Free text in guides, which stays green after a command is renamed or a flag removed",
            why="Free text stays green after a command is renamed or a flag is removed.",
        ),
        Rejected(
            "The meta-code running every command with `--help` itself, where a program that ignores the flag would really run",
            why="A program that ignores `--help` would really run, so the meta-code declares a help-checked command only for a program known to answer it.",
        ),
    ),
    why="A command written as free text stays green after it is renamed, while an object is checked against the program that provides it.",
    text=(
        "A project declares a `HelpCommand` for a program known to answer `--help`, or checks a `Command` otherwise; declared helps run at once, and all but a timely success runs again alone.",
        "The knowledge system's own subcommands are read from the meta-code's registry, so they need no object.",
    ),
    tests=(F + "commands/expected/check.txt", F + "commands/expected/guide.txt"),
)

plain_overwrite = Decision(
    summary="Updating a project's meta-code is a plain overwrite, because the project's own classes and settings live in its own files.",
    because=(knowledge_system.updated,),
    options=(
        Rejected(
            "A copy each project patches",
            why="A patched copy drifts from every other project and from the fixtures.",
        ),
    ),
    why="A patched copy drifts from every other project and from the fixtures, while the project's own classes live in its own files.",
    text=("A patched copy drifts from every other project and from the fixtures.",),
)

object_warnings = Decision(
    summary="Objects warn through `warn()` only where no requirement is violated yet, keep `check()` for what fails, and aggregate rule warnings so briefings stay within the node limit.",
    because=(knowledge_system.custom_warnings, knowledge_system.measured),
    options=(
        Rejected(
            "Adding severity levels to `check()` return values",
            why="A failure carrying a severity lets a violated requirement pass as a warning.",
        ),
        Rejected(
            "Listing every file over the soft limit on its own briefing line",
            why="Aggregating per rule stops a large tree from blowing the node limit.",
        ),
    ),
    why="A notice that violates no requirement yet does not stop a commit, while `check()` stays for what fails.",
    text=(
        "A warning is one briefing line per rule, so a large tree stays inside the node limit, and a soft size threshold or a reason many objects name is what remains to warn about.",
    ),
    tests=(F + "limits/expected/briefing.txt", F + "limits/expected/check.txt"),
)

layered_meta = Decision(
    summary="Each language's meta-code is a `_meta/` package of layers, where a file imports only its own layer or one its module depends on.",
    because=(
        engineering.file_lines_guarded,
        plain_overwrite,
        constraints.standard_library_only,
    ),
    options=(
        Rejected(
            "One file per language, which grew past four times the project's own line limit and let object classes read the runner's globals",
            why="One file grew past four times the project's own line limit and let object classes read the runner's globals.",
        ),
        Rejected(
            "A package split by moving text alone, which keeps the upward dependencies that make a small change load the whole engine",
            why="Moving text alone keeps the upward dependencies that make a small change load the whole engine.",
        ),
    ),
    why="A change to one layer should load that layer and what it rests on, never the whole engine.",
    text=(
        "Both languages use the same layers, and the same file name wherever both need the file, so a change finds its twin without a search.",
        "`meta/update` replaces a project's `_meta/` directory whole, so a renamed or removed file leaves nothing behind.",
        "The package needs no build step: Python imports it as a package, and Node runs `_meta/index.ts` by type stripping.",
    ),
)

one_ambient_run = Decision(
    summary="The loaded graph, the project's settings and the per-run caches live in one lowest-layer `core/runtime` file that loading and evaluating set.",
    because=(layered_meta,),
    options=(
        Rejected(
            "Passing a context to every `check()` and `warn()`, which every project class would accept although a process runs one package",
            why="Every project class would have to accept a context although a process runs one package.",
        ),
        Rejected(
            "Module globals beside the runner, which made object classes depend upward on it",
            why="Module globals beside the runner made object classes depend upward on it.",
        ),
    ),
    why="One lowest-layer home for the loaded graph and the per-run caches lets every layer read the run without importing the runner.",
)

behaviour_on_the_class = Decision(
    summary="A class renders, shows and cites its own instances, so a new element or class is added in one place.",
    because=(layered_meta,),
    options=(
        Rejected(
            "Central renderer and inspector functions that branch on `isinstance`, which every new element must edit in several places",
            why="Every new element would have to edit several central functions that branch on `isinstance`.",
        ),
    ),
    why="A new element or class is added in one place when it renders, shows and cites its own instances.",
)

record_before_acting_only = Decision(
    summary="Authorized changes save durable rules before edits and reusable scripts or costly methods with the change; read-only investigations propose them and account for temp scripts; unacted discussion stays unrecorded and unprompted.",
    because=(
        governance.written,
        engineering.objects_first,
        control.knowledge_true,
    ),
    options=(
        Rejected(
            "Auto-writing preferences into objects or a staging inbox during discussion, which commits unformed ideas and breaks strict graph checks",
            why="Auto-writing commits unformed ideas and breaks the strict graph checks.",
        ),
        Rejected(
            "Ending unacted discussion with a proposed-writes list for still-forming decisions, which taxes the user's attention",
            why="A proposed-writes list at the end of a still-forming discussion taxes the user's attention.",
        ),
    ),
    why="Recording before code turns writing requirements into an understanding check, so a conflict or missing motivation stops the agent before it touches code.",
    text=(
        "Recording before code turns writing requirements into an understanding check: conflicts or missing motivation stop the agent with concrete options before code is touched.",
        "Unacted discussion stays out of the repository because decisions not yet put to work are cheap to drop and expensive to tidy.",
        "A read-only investigation is different: a verified mechanism or working script already exists, so proposing it and accounting for temp scripts avoids making the next session rebuild it.",
    ),
)

binding_and_show = Decision(
    summary="Render a module's requirements as a numbered tree, print every rule, list and field of a view whole, and let a node over the limit fail the check.",
    because=(
        knowledge_system.object_inspection,
        knowledge_system.where_measured,
        facts.context_cost,
    ),
    options=(
        Rejected(
            "One hook for both `where` and `show`, skipping `Debt` as a special case, which leaves a misleading name that invites other subclasses to dump full records into `where`",
            why="A hook shared by `where` and `show` leaves a misleading name that invites other subclasses to dump full records into `where`.",
        ),
        Rejected(
            "A free-form hook for `show` alongside a second hook for `where`, which duplicates field declarations that `show` already reflects automatically and silently hides migrated overrides from `where`",
            why="A second hook duplicates field declarations that `show` already reflects, and silently hides migrated overrides from `where`.",
        ),
        Rejected(
            "Configurable output budgets and warnings, which permit unreadable nodes to pass the check",
            why="A configurable budget permits unreadable nodes to pass by raising it.",
        ),
        Rejected(
            "Writing out every line of the requirement tree, which repeats on each module's page the sentences of requirements it only reaches",
            why="Those sentences were most of the oversized pages, and one command reads each of them.",
        ),
        Rejected(
            "Listing a rule only under the nearest requirements it reaches, which drops from a page the requirements its rules rest on through another object",
            why="A page that stops naming a requirement lets a change break it unseen.",
        ),
        Rejected(
            "Folding an oversized node, its rules to one line each or its lists to counts, so that it fits the limit",
            why="Folding hides growth from the limit: content keeps arriving while the check stays green, and the reader still takes in all of it in more steps.",
        ),
    ),
    why="A node that prints all it holds keeps the limit a real signal: what outgrows it fails and is redesigned, never made to fit by hiding part of it.",
    text=(
        "A feature the module satisfies is expanded into its sub-features and stories, while below a top line a goal shows every requirement the module claims and every one a rule of the module rests on, with the lines above them.",
        "A story a rule rests on is nested under its feature, and no intermediate line gives way to its child, because a requirement sentence that disappeared would hide what the module claims.",
        "A nested line keeps the number it has in the feature's own listing.",
        "The module's tree writes out only a requirement the module itself satisfies, and every other line is the last segment of its name, whatever the page's size.",
        "A requirement tree prints every level whatever the node's size, so a tree over the limit fails the check.",
        "A child module's node holds its own objects and one line per module above that has something, while `where` prints the path lines, one line per module of the chain with its counts, and the rules naming the file, never a requirement tree.",
        "Every section heading states the command that opens its children once, never on each child line.",
        "A node lists every module it depends on and every module that uses it by name, and `types` groups classes by their defining file, so a node over the limit fails the check.",
        "`where` prints its rules and `used` chain whole, and `show` lists every item of a list field on a line of its own.",
        "`show` prints every non-empty field and relation by reflection, including rejected option reasons.",
        "Compact entries omit structured rejected option reasons, retain plain strings whole and render referenced options by summary.",
        "`Debt` and `Evidence` set `cascades = False` so a module counts them among its counted objects instead of listing them as its rules.",
    ),
    tests=(
        F + "clean/expected/show.txt",
        F + "clean/expected/where-roomy.txt",
        F + "limits/expected/check.txt",
        F + "broken/expected/check.txt",
        F + "deep/expected/area-full.txt",
        F + "deep/expected/area-opened.txt",
    ),
)
