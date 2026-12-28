"""Knowledge as checked objects: what is rendered from them, and what must fail when it drifts."""

from ...._meta import Criterion, Feature, Story, control
from ... import product, users

F = "meta/fixtures/"

objects = Feature(
    summary="Knowledge as objects in the project's own language, from which every tracked file is rendered",
    serves=(product.maintainable,),
    qualities=(
        control.knowledge_true,
        control.need_traced,
        control.nothing_unused,
        control.boundary_stated,
        control.goals_approached,
    ),
    excludes=(
        "A record of one event, such as an incident analysis, which stays prose.",
        "Code comments that cite knowledge objects or documents: the objects already reach the code.",
    ),
)
all_objects = Story(
    summary="Every long-term fact an object",
    of=objects,
    user=users.user,
    situation=users.knowledge_change,
    want="All long-term knowledge, guides included, kept in a form agents maintain as well as they maintain code, with every tracked file generated from it.",
    so_that="A wrong, bloated or stale statement fails a check instead of drifting, and agents' weakness at prose stops being the project's.",
    text=(
        "What a type, a reference or a check can state is stated there and in no prose, so changing the code forces the change to its knowledge.",
        "Knowledge is written in the project's own language, whose type checker holds its references, so a project installs nothing else for it.",
        "What the architecture template asks has at least one object each, because an aspect no check asks for is left out whole.",
    ),
)
rendered_only = Criterion(
    summary="A tracked file that disagrees with the knowledge it is generated from fails the check.",
    of=all_objects,
    tests=(F + "broken/expected/check.txt::differs from its objects",),
)
one_sentence = Criterion(
    summary="A statement padded past one sentence fails the check, during a migration too, rather than waiting as a warning.",
    of=all_objects,
    tests=(F + "broken/expected/check.txt::over 240; say less",),
)
by_command = Criterion(
    summary="A guide that only agents read exists in one form, printed by a command, with no tracked copy beside it.",
    of=all_objects,
    tests=(F + "guides/cases::guide", F + "guides/cases::no-guide 1 guide nothing"),
)
unprintable_fails = Criterion(
    summary="What a guide or page cannot print or cite fails the check, and `guide` refuses it with a message instead of printing around it.",
    of=all_objects,
    tests=(
        F + "broken/expected/check.txt::renders nothing",
        F + "broken/expected/check.txt::cannot be cited",
        F + "broken/cases::guide-unprintable 1 guide unprintable",
        F + "reasons/cases::guide-bad-when 1 guide bad_when",
        F + "dangling/cases::guide-dangling 1 guide dangling",
        F + "dangling/cases::render-dangling 1 render",
        F + "unrenderable/expected/check.txt::renders nothing",
        F + "unrenderable/cases::guide-nested 1 guide nested",
    ),
)
misdeclared = Criterion(
    summary="A field that would hide a method, an object or the project settings given an undeclared field, or an element constructed in a form other than its own, fails at import and says why.",
    of=all_objects,
    tests=(
        F + "shadow/cases::briefing 1",
        F + "construction/cases::briefing 1",
        F + "undeclared/cases::briefing 1",
        F + "misset/cases::briefing 1",
    ),
)
document_reason_is_its_own = Criterion(
    summary="A `Document` whose every reason also excuses another `Document` fails, since it excuses neither.",
    of=all_objects,
    tests=(F + "guides/expected/check.txt::hand-written prose whose reason",),
)
reason_carried_by_many_warns = Criterion(
    summary="Any object that more objects name as their reason than the project's `reason_limit` warns that it is probably several dimensions.",
    of=all_objects,
    tests=(
        F + "reasons/expected/check.txt::probably several dimensions",
        F + "reasons/cases::briefing",
        F + "reasons/expected/check.txt::probably several dimensions",
    ),
)
refined_need_is_named_by_part = Criterion(
    summary="An object that names a need refined into parts fails until it names only the part it rests on.",
    of=all_objects,
    tests=(
        F + "reasons/expected/check.txt::name the part it rests on",
        F + "reasons/expected/check.txt::and its part",
    ),
)
evidence_covers_its_files = Criterion(
    summary="A file an `Evidence` names, and the directory named like it, need no `Document`: a Markdown file there is not counted as unregistered.",
    of=all_objects,
    tests=(
        F
        + "limits/expected/check.txt::1 file matches **/*.md and no Document or Generated names them",
    ),
)
unregistered_docs_fail = Criterion(
    summary="Any tracked or unignored Markdown file outside `Generated` fails unless backed by a `Decision` or `Debt` via `Document` or `EveryFileIsDocument.whitelist`.",
    of=all_objects,
    tests=(
        F + "broken/expected/check.txt::no Document or Generated names them",
        F + "broken/expected/check.txt::requires a Decision or Debt in `because`",
        F + "limits/expected/check.txt::whitelist for docs/bad.md",
    ),
)
