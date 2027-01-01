"""Objects checked against the code, the warnings they raise, and the lifecycle of unreferenced objects."""

from ...._meta import Criterion, Story
from ... import users
from .briefing import briefing
from .objects import objects

F = "meta/fixtures/"

connected = Story(
    summary="Objects checked against the code",
    of=objects,
    user=users.user,
    situation=users.code_change,
    want="The objects that describe code, and every command an agent is told to run as part of its module, checked against what builds and runs, in the gate, each project deciding how.",
    so_that="No knowledge is left describing a system that no longer exists, and no guide silently names a command that is gone.",
)
abstract_check = Criterion(
    summary="A class that describes code cannot be instantiated until the project implements its check.",
    of=connected,
    tests=(F + "clean/expected/types.txt::- model (1): CodeObject",),
)
clean_passes = Criterion(
    summary="A knowledge package whose objects agree with the code passes check with exit zero.",
    of=connected,
    tests=(F + "clean/cases::check 0 check",),
)
commands_owned = Criterion(
    summary="A command belongs to one module, which `where` and `area` list it under, is checked by the project, and fails when no guide or page cites it.",
    of=connected,
    tests=(
        F + "commands/expected/check.txt::no guide or page cites it",
        F
        + "commands/expected/area-rules.txt::[bin/shop add --force <item>] Adds stock",
        F + "commands/cases::area",
        F + "commands/expected/where.txt::bin/shop belongs to modules.shop",
    ),
)
commands_current = Criterion(
    summary="A written run of the project's programs or of a declared command family that no command matches, or with a flag it lacks, fails the check.",
    of=connected,
    tests=(
        F + "commands/expected/check.txt::starts like no Command declared for it",
        F + "commands/expected/check.txt::names no knowledge command",
        F + "commands/cases::guide",
    ),
)
extensible_warnings = Story(
    summary="Custom checks that warn where no requirement is violated yet",
    of=objects,
    user=users.user,
    situation=users.knowledge_schema,
    want="Rules and code objects to emit warnings in every briefing for pressures that violate no requirement yet, such as a soft size threshold.",
    so_that="A soft limit stays visible every session without failing a change that meets every requirement.",
)
custom_warnings = Criterion(
    summary="An object's `warn()` output appears in every briefing's health line without failing `check`, while a raising or hanging `warn()` fails safely.",
    of=extensible_warnings,
    tests=(
        F + "limits/cases::briefing 0",
        F + "limits/expected/briefing.txt::6 warnings:",
        F + "limits/expected/briefing.txt::19 failing",
        F + "limits/expected/check.txt::warn raised",
    ),
)
collected = Story(
    summary="What nothing rests on leaves",
    of=objects,
    user=users.user,
    situation=users.knowledge_change,
    want="A decision, piece of evidence or concept that nothing references to leave the project, with references allowed in any direction but a cycle.",
    so_that="Decisions stop only accumulating, and one leaves when what rested on it stops naming it.",
)
orphans_fail = Criterion(
    summary="An object of a collected class that nothing references fails the check.",
    of=collected,
    tests=(F + "broken/expected/check.txt::nothing references it",),
)
arc42 = Story(
    summary="Each class answers one arc42 question",
    of=objects,
    user=users.user,
    situation=users.knowledge_change,
    want="Each knowledge class to carry the arc42 question it answers, and a chapter with nothing to say to hold an ordinary object saying so.",
    so_that="An agent writes only what the chapter asks, and no chapter becomes an empty promise.",
)
questions_shown = Criterion(
    summary="`types` prints each class with the question it answers.",
    of=arc42,
    tests=(F + "clean/expected/types-group.txt::What must the product achieve",),
)
builders_are_no_user = Criterion(
    summary="The questions of `User`, `Agent` and `Actor` say that whoever builds or maintains the product is none of them.",
    of=arc42,
    tests=(
        F + "clean/expected/types-group.txt::never someone who builds or maintains it",
    ),
)
chapters_held = Criterion(
    summary="An arc42 chapter with no object fails the check.",
    of=arc42,
    tests=(F + "broken/expected/check.txt::has no object",),
)
module_guides = Story(
    summary="Large modules carry a code-checked developer guide in their module view",
    of=briefing,
    agent=users.agent,
    situation=users.code_change,
    want="Every large module to carry a developer guide inside its module view that cites real files, directories or symbols it owns, failing check when a large module lacks one or a cited target drifts.",
    so_that="I understand a module's flow, code map and pitfalls top-down from its view instead of blindly searching its files.",
)
large_module_gated = Criterion(
    summary="A module whose recursive non-generated file count exceeds `EveryLargeModuleHasGuide.max_files` (default 20) fails the check when it has no guide sections, unless whitelisted with a `Decision`.",
    of=module_guides,
    tests=(
        F + "module_guides/cases::check",
        F + "module_guides_broken/expected/check.txt::over 20, and no guide sections",
    ),
)
source_refs_checked = Criterion(
    summary="A module's guide must cite at least one `Source` it owns, and every `Source` fails when its path is missing, its directory has no tracked files, its symbol is absent, or in a module guide it lies outside the module.",
    of=module_guides,
    tests=(
        F + "module_guides_broken/expected/check.txt::module guide cites no code",
        F + "module_guides_broken/expected/check.txt::path does not exist",
        F + "module_guides_broken/expected/check.txt::is not found in",
        F + "module_guides_broken/expected/check.txt::does not belong to",
        F + "module_guides_broken/expected/check.txt::cannot be checked on directory",
    ),
)
module_guide_viewed = Criterion(
    summary="`area <module>` lists the module's guide section titles at the top, and `area <module> guide` prints every section in full with any scenarios involving the module.",
    of=module_guides,
    tests=(
        F + "module_guides/cases::area",
        F + "module_guides/expected/area.txt::### Guide",
        F + "module_guides/expected/area.txt::- Editing pitfalls",
        F + "module_guides/cases::area-guide",
        F + "module_guides/expected/area-guide.txt::| Code | Role |",
        F + "module_guides/expected/area-guide.txt::## Editing pitfalls",
        F + "module_guides/expected/area-guide.txt::## Scenarios",
    ),
)
