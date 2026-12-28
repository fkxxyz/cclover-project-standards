"""Repository governance and the meta-code every project carries."""

from ...._meta import Criterion, Story
from ... import users
from .objects import objects

F = "meta/fixtures/"

repository_governance = Story(
    summary="Repository layout, norms and knowledge maintenance checked as first-class governance",
    of=objects,
    user=users.user,
    situation=users.knowledge_change,
    want="Repository placement, engineering and verification norms, and how the knowledge system itself is maintained kept as checked governance objects with a dedicated query and completeness check.",
    so_that="Agents know where files belong and how to work in and maintain the repository without relying on memory or cluttering the architecture view.",
)
placement_checked = Criterion(
    summary="A `Placement` object states where a kind of file belongs, checks that its base path exists unless marked optional, and appears in the `governance` query.",
    of=repository_governance,
    tests=(
        F + "clean/expected/governance-layout.txt::standards.src_layout",
        F + "broken/expected/check.txt::path does not exist",
    ),
)
governance_complete = Criterion(
    summary="Missing any of the three governance kinds (`layout`, `workflow`, `knowledge`) fails `check`, and `governance` prints standards, placements, rules and managed files outside `(whole system)`.",
    of=repository_governance,
    tests=(
        F + "clean/expected/governance.txt::# Shop: governance",
        F + "clean/expected/governance-layout.txt::# Shop: governance (layout)",
        F + "clean/cases::governance-bad 1 governance bogus",
        F + "broken/expected/check.txt::governance kind",
    ),
)
every_path_guarded = Criterion(
    summary="A tracked top-level path owned by no module fails with or without an `EveryPathHasPart`, which only adds exclusions and a reasoned whitelist.",
    of=repository_governance,
    tests=(
        F + "limits/expected/check.txt::no module owns",
        F + "used/expected/check.txt::no module owns knowledge",
    ),
)
own_language = Story(
    summary="The meta-code in the project's language",
    of=objects,
    user=users.user,
    situation=users.migration,
    want="The meta-code copied into each project in its own language, Python or TypeScript, and kept current by an update tool.",
    so_that="A TypeScript project need not bring in Python.",
)
green_after_update = Story(
    summary="A project green again after a meta-code update",
    of=objects,
    agent=users.agent,
    situation=users.migration,
    want="The update to fail while a check fails and to name what to read, so that a fresh agent repairs the project from that alone.",
    so_that="No project is left red or repaired with invented requirements.",
)
red_update_fails = Criterion(
    summary="`meta/update` exits non-zero when a project's check fails and names the guide that says what to do.",
    of=green_after_update,
    manual="Run `meta/update` on a project whose check fails and read its exit status and last line.",
)
updated = Criterion(
    summary="One command copies the current meta-code in the project's language into the projects named and runs their check.",
    of=own_language,
    manual="Run `meta/update` on a Python or TypeScript project and confirm it replaces `knowledge/_meta/` and runs `check`.",
)
typescript = Criterion(
    summary="A TypeScript project gets a TypeScript copy whose output matches the Python one on every fixture.",
    of=own_language,
    tests=(
        F + "clean/expected/briefing.txt::# Shop: briefing",
        F + "clean/expected/types-group-own.txt::Directory [arc42 5]",
        F + "broken/expected/check.txt::bound to several names",
        F + "guides/expected/guide.txt::# Working",
        F + "limits/expected/check.txt::whitelist for",
        F + "reasons/expected/check.txt::probably several dimensions",
        F + "import-error/expected/briefing.txt::IMPORT ERROR, fix this first",
    ),
)
