"""Decisions on tests, whitelists, size limits and the reasons that checks rest on."""

from ..._meta import Decision, Rejected, control
from ...requirements import product
from ...requirements.features import engineering
from ...requirements.features import governance
from ...requirements.features import knowledge_system

F = "meta/fixtures/"

tests_on_claims_only = Decision(
    summary="Only verifiable claim classes (criterion, quality, constraint, scenario, concept, decision and rule) carry `tests`, never modules.",
    because=(engineering.admitted, engineering.orphan_tests_fail),
    options=(
        Rejected(
            "Allowing `Module` to hold `tests`",
            why="A module is a structural noun, so `Module.tests` becomes a catch-all drawer that defeats anti-bloat.",
        ),
        Rejected(
            "Creating a separate architecture object for each internal helper function's unit tests",
            why="Tests for internal helpers belong on the boundary or on the claim the helper serves, so retiring the claim retires them too.",
        ),
    ),
    why="A module is a structural noun rather than a claim, so tests hung on it outlive the requirement they were meant to prove.",
    text=(
        "A module is a structural noun rather than a claim, so `Module.tests` becomes a catch-all drawer that defeats anti-bloat.",
        "Tests for internal helpers belong on the boundary or on the claim the helper serves, so retiring the claim retires them too.",
    ),
    tests=(F + "clean/expected/types.txt", F + "broken/expected/check.txt"),
)

stale_prose_is_caught_lightly = Decision(
    summary="Prose that code can outgrow is shrunk into types, references and checks, and what remains is judged by the agent that reads it, with no machinery that records or gates its freshness.",
    because=(control.knowledge_true, product.fast_gate),
    options=(
        Rejected(
            "A stored fingerprint of the code behind each sentence, confirmed again when it changes",
            "Every change would ask for confirmations an agent gives without reading",
        ),
        Rejected(
            "A commit hook that stops a commit until the related sentences are acknowledged",
            "Agents already run the checks asked of them, so blocking adds cost and no attention",
        ),
        Rejected(
            "A second agent re-choosing each reference without seeing the first choice",
            "It costs more than the wrong references it finds, which show whenever they are printed beside their requirement",
        ),
    ),
    why="What remains after types, references and checks is read by an agent that can judge it, while machinery would cost more than the prose it guards.",
)

lightweight_test_guard = Decision(
    summary="Orphan and fake test paths are checked by a lightweight rule over declared globs with optional `unmigrated` prefixes, rather than parsing runner configs or scanning the whole tree.",
    because=(
        engineering.orphan_tests_fail,
        engineering.legacy_tests_warned,
        product.fast_gate,
    ),
    options=(
        Rejected(
            "Scanning the whole repository or parsing test-runner configuration to catch hidden tests outside the test directory",
            why="Agents fail by forgetting to anchor or retire tests, not by hiding them, so heavy scanning would slow the gate without matching the real risk.",
        ),
    ),
    why="Agents follow the declared test layout and fail by forgetting to anchor or retire a test, so a lightweight rule over declared globs catches the real risk without slowing the gate.",
    text=(
        "Agents follow the declared test layout and fail by forgetting to anchor or retire tests, not by hiding them, so heavy defensive scanning would slow the gate without matching the real risk.",
    ),
    tests=(F + "broken/expected/check.txt", F + "migrating/expected/check.txt"),
)

reasoned_whitelist = Decision(
    summary="File and directory limit whitelists accept only `Decision` (silent) or `Debt` (warned) objects over `git ls-files` paths, and fail when stale.",
    because=(
        engineering.reasoned_whitelist,
        governance.reasons,
        lightweight_test_guard,
    ),
    options=(
        Rejected(
            "Free-text reason strings in the whitelist",
            why="A free-text string lets an agent self-exempt with a trivial diff.",
        ),
        Rejected(
            "Hard-coded directory ignore lists instead of `.gitignore` via `git ls-files`",
            why="A hard-coded ignore list drifts from what Git tracks, so an entry names a path that is not there or misses one that is.",
        ),
    ),
    why="A free-text string lets an agent self-exempt with a trivial diff, whereas a `Decision` or `Debt` carries checked premises and leaves automatically when the entry is retired.",
    text=(
        "A free-text string lets an agent self-exempt with a trivial diff, whereas a `Decision` or `Debt` carries checked premises and leaves automatically when the whitelist entry is retired.",
    ),
    tests=(F + "limits/expected/briefing.txt", F + "limits/expected/check.txt"),
)

size_ratchet = Decision(
    summary="In `FileLineLimit` a `Decision` excuses a file bare, while a `Debt` is `Oversize(debt, lines)` and holds it at exactly that count.",
    because=(engineering.file_lines_ratcheted, reasoned_whitelist),
    options=(
        Rejected(
            "A Debt entry that excuses a file from any limit",
            why="Without a recorded count one such file went from 630 to 1448 lines in 18 days.",
        ),
        Rejected(
            "A recorded count on every entry, which freezes a file whose size is right",
            why="A file whose size a Decision says is right should still be allowed to shrink.",
        ),
        Rejected(
            "A second mapping from the same paths to their counts",
            why="A second mapping repeats the whitelist paths and drifts from them.",
        ),
        Rejected(
            "A recorded count used as a ceiling, leaving a shrunk file room to grow back",
            why="A file that shrinks would keep the room to grow back to where its Debt once stood.",
        ),
    ),
    why="A Debt says the size is wrong and carried, so its count may only shrink while a Decision excuses a file as it stands.",
    text=(
        "A Debt says the size is wrong and carried, and without a count one such file went from 630 to 1448 lines in 18 days.",
    ),
)

document_fails_until_its_reason_is_its_own = Decision(
    summary="A `Document` fails until a `Decision` that only it rests on says why it stays hand-written, and an entry file is a `Page`, not a `Document`.",
    because=(
        knowledge_system.document_reason_is_its_own,
        knowledge_system.unregistered_docs_fail,
    ),
    options=(
        Rejected(
            "Accepting one shared `Decision` such as 'readers and tools open Markdown' for every document",
            why="A reason that holds for any Markdown file excuses none of them.",
        ),
        Rejected(
            "A new class for entry files, since `Page` already renders `AGENTS.md`, `SKILL.md` and `README.md` from objects",
            why="`Page` already renders the entry files from objects, so a second class would duplicate it.",
        ),
        Rejected(
            "Warning instead of failing, which spares existing projects, while the projects are in development and owe no compatibility",
            why="Projects are in development and owe no compatibility, so a warning would only leave the prose unowned.",
        ),
    ),
    why="A reason that holds for any Markdown file excuses none, so a registered file is a standing exception until its own reason is written.",
    text=(
        "A reason that holds for any Markdown file excuses none, so a registered file is a standing exception until its own reason is written.",
        "The check counts a `Decision` shared with another `Document` as no reason, and a project then writes one per document or turns the prose into objects.",
    ),
    tests=(F + "guides/expected/check.txt::hand-written prose whose reason",),
)

a_reason_is_one_dimension = Decision(
    summary="A reason is one dimension: naming a need that is refined into parts fails, and a reason named by more than `Project.reason_limit` objects warns, whatever its class.",
    because=(
        knowledge_system.reason_carried_by_many_warns,
        knowledge_system.refined_need_is_named_by_part,
    ),
    options=(
        Rejected(
            "Failing the count, which whether a reason is several dimensions is a judgment and a project can answer by moving dependents around",
            why="Whether a reason is several dimensions is a judgment, and a project could answer a failure by moving its dependents around.",
        ),
        Rejected(
            "Warning only for a Constraint, Concept or Decision, which left out the goals and qualities, the most cited reasons of the first project measured",
            why="Goals and qualities were the most cited reasons of the first project measured, so a warning for the other classes alone would miss them.",
        ),
        Rejected(
            "Counting every relation that rests on, which made a module with many known gaps look like a catch-all",
            why="A module with many known gaps rests on many things, which is not the same as one reason being a catch-all.",
        ),
        Rejected(
            "Grouping the dependents by the other reasons they name, which cannot tell a narrower reason from a peer need",
            why="Two reasons named together may be a narrow one and a peer one, which grouping cannot tell apart.",
        ),
        Rejected(
            "Checking the reason's wording, such as a banned word, which a catch-all avoids by choosing another",
            why="A catch-all avoids a banned word by choosing another word and stays a catch-all.",
        ),
        Rejected(
            "Failing an object that names a reason and another reason that rests on it, which reads `because` as inherited when it also says what the object builds on: a rule serves the hook's speed and builds on the cache that serves it too",
            why="Two reasons of one object may say what it serves and what it builds on, so failing that pair would forbid a true statement.",
        ),
    ),
    why="A reason many objects cite is easy to write and satisfies every `because`, yet it excuses none of them.",
    text=(
        "A reason many objects cite is easy to write and satisfies every `because`, yet it excuses none of them.",
        "The count is of the objects that name it in their reason field, and a project turns the warning off with `reason_limit=None`.",
        "Only a refinement is certain to be redundant, because a part says all of what the whole would say of it; a decision or constraint between two reasons says something more.",
        "A quality refines a goal or another quality, each part with a measurable target of its own, and an object then names the part: the split is what the check holds in place.",
    ),
    tests=(
        F + "reasons/expected/check.txt::probably several dimensions",
        F + "reasons/expected/check.txt::name the part it rests on",
    ),
)

why_where_it_surprises = Decision(
    summary="A rule's or choice's `why` is optional and written only where a reader would otherwise think the rule wrong, while the criterion or measurable quality it keeps true stays required.",
    because=(
        knowledge_system.specific_reason,
        control.knowledge_lean,
        governance.reasons,
    ),
    options=(
        Rejected(
            "Requiring a `why` on every rule and choice, which lengthened the material by a third",
            why="A test with zero-memory small models judging 16 real rules showed adding every why changed almost no judgment while lengthening the material by a third.",
        ),
    ),
    why="A why that changes no reader's judgment costs every reader who loads the rule, while the criterion it names is what lets a reader judge whether a change still meets it.",
    text=(
        "A why that is written is still shown in `show`, in a rule's one-line summary and in its full entry.",
    ),
    tests=(F + "reasons/expected/check.txt", F + "clean/expected/check.txt"),
)

default_document_guard = Decision(
    summary="Unowned by default fails: Markdown that no `Generated`, `Document` or `Evidence` names, and a top-level path no module owns, excused only by a `Decision` or `Debt`.",
    because=(
        knowledge_system.unregistered_docs_fail,
        knowledge_system.evidence_covers_its_files,
        knowledge_system.every_path_guarded,
        reasoned_whitelist,
    ),
    options=(
        Rejected(
            "A rule each project opts into, such as `EveryFileIsDocument` or `EveryPathHasPart`, which the project that needs it never declares",
            why="A project that needs the guard never declares the rule that would have caught its unowned prose.",
        ),
        Rejected(
            "Hardcoding filename exemptions such as AGENTS.md and README.md",
            why="A hard-coded exemption lets a file go unnamed, and the next entry file is exempt by name too.",
        ),
        Rejected(
            "Allowing unreasoned `Document` entries or bare `exclude` globs",
            why="An unreasoned Document or bare exclude lets unobjectified prose and unowned paths accumulate silently.",
        ),
    ),
    why="Unobjectified prose and unowned paths accumulate silently unless the default is to fail and only a recorded reason excuses a file.",
    text=(
        "Leaving the guard opt-in or letting `Document` and `exclude` skip reasons lets unobjectified prose and unowned paths accumulate silently, and what has no owner is out of control.",
        "Every surviving hand-written Markdown file requires either a `Decision` proving why it stays a human/external manual or a `Debt` keeping it visible until retired.",
    ),
    tests=(
        F + "broken/expected/check.txt::no Document or Generated names them",
        F + "broken/expected/check.txt::requires a Decision or Debt in `because`",
        F + "limits/expected/check.txt::Debt-whitelisted document",
        F + "limits/expected/check.txt::whitelist for docs/bad.md",
    ),
)
