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
    summary="Objects emit warnings through `warn()`, keeping `check()` for blocking failures and aggregating rule warnings so briefings stay within the node limit.",
    because=(knowledge_system.custom_warnings, knowledge_system.measured),
    options=(
        Rejected(
            "Adding severity levels to `check()` return values",
            why="Keeping `check()` as a list of failure strings preserves compatibility with existing projects.",
        ),
        Rejected(
            "Listing every oversized file on its own briefing line",
            why="Aggregating per rule stops a large legacy tree from blowing the node limit.",
        ),
    ),
    why="A warning that blocks the commit stops work a project can carry, while a separate `warn()` keeps `check()` for what blocks.",
    text=(
        "Keeping `check()` as a list of failure strings preserves compatibility with existing projects, while aggregating per rule stops a large legacy tree from blowing the node limit.",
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
    summary="Render a module's requirements as a numbered tree, fold flat object sets and oversized dependency lists, and open matching file rules in full only while they fit.",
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
    ),
    why="A node that folds before it overflows keeps a reader choosing a branch instead of opening every part to find anything.",
    text=(
        "A feature the module satisfies is expanded into its sub-features and stories, while below a top line a goal shows every requirement the module claims and every one a rule of the module rests on, with the lines above them.",
        "A story a rule rests on is nested under its feature, and no intermediate line gives way to its child, because a requirement sentence that disappeared would hide what the module claims.",
        "A nested line keeps the number it has in the feature's own listing.",
        "A requirement tree over the limit leaves out its deepest levels first, each remaining line counting what lies beneath it and opening by its number.",
        "A child module's node holds its own objects and one line per module above that has something, while `where` prints the path lines, one line per module of the chain with its counts, and the rules naming the file, never a requirement tree.",
        "Every section heading states the command that opens its children once, never on each child line.",
        "A node over the limit folds its `Depends on:` and `Used by:` names into counts by parent module, and `types` groups classes by their defining file, so a node holds nothing splitting cannot shrink.",
        "`where` folds the file's rules to one line each, then the `used` chain to its first and last hop, so it is over only when its chain lines with one line per rule cannot fit beside the path lines.",
        "`show` prints every non-empty field and relation by reflection, including rejected option reasons, and folds a list field to its count and `show <name> <field>` when the node would not fit.",
        "Compact entries omit structured rejected option reasons, retain plain strings whole and render referenced options by summary.",
        "`Debt` and `Evidence` set `cascades = False` so a module counts them among its counted objects instead of listing them as its rules.",
    ),
    tests=(
        F + "clean/expected/show.txt",
        F + "clean/expected/where-roomy.txt",
        F + "limits/expected/check.txt",
        F + "broken/expected/check.txt",
        F + "deep/expected/area-folded.txt",
        F + "deep/expected/area-opened.txt",
    ),
)
