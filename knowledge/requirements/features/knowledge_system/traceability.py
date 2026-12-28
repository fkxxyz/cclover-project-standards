"""Every choice traced to a confirmed need, and every need delivered and verified."""

from ...._meta import Criterion, Story
from ... import users
from .objects import objects

F = "meta/fixtures/"

needs_below = Story(
    summary="Requirements the rest stands on",
    of=objects,
    user=users.user,
    situation=users.knowledge_change,
    want="Requirements kept as objects that the architecture and the guides reference, holding only what still holds a month later.",
    so_that="The wording of every guide comes from what I need instead of being restated in each place.",
)
downward = Criterion(
    summary="A requirement that references the architecture fails the check.",
    of=needs_below,
    tests=(F + "broken/expected/check.txt::from a Feature cannot reach",),
)
inferred_warned = Criterion(
    summary="A requirement an agent inferred is listed in every briefing until the user confirms it.",
    of=needs_below,
    tests=(
        F + "migrating/expected/check.txt::provisional: inferred by an agent",
        F + "migrating/cases::briefing",
    ),
)
traced = Story(
    summary="Everything built traces to who needs it",
    of=objects,
    user=users.user,
    situation=users.knowledge_change,
    want="Every choice to lead back to a confirmed need, every need delivered and verified, and every code file reached from something declared, the check failing where any of these breaks.",
    so_that="Nothing is built for nobody, no need goes undelivered, and no file is left without an owner, which puts a project out of control.",
)
grounded_choices = Criterion(
    summary="A choice whose reasons reach no confirmed feature, story, criterion or quality fails the check.",
    of=traced,
    tests=(
        F + "traceability/expected/check.txt::reaches no confirmed feature",
        F + "traceability/expected/check.txt::reaches only unconfirmed requirements",
        F + "traceability/expected/check.txt::gives no reason",
        F + "broken/expected/check.txt::a Scenario's `serves` names only",
    ),
)
needs_delivered = Criterion(
    summary="A module behind no confirmed requirement, and a goal, problem, feature, story or quality nothing delivers, or a project with no confirmed story, fails the check.",
    of=traced,
    tests=(
        F + "traceability/expected/check.txt::satisfies no confirmed requirement",
        F + "traceability/expected/check.txt::has no story",
        F + "traceability/expected/check.txt::no module satisfies it",
        F + "traceability/expected/check.txt::no feature serves it",
        F + "traceability/expected/check.txt::nothing references it",
        F + "unrenderable/expected/check.txt::no confirmed story",
    ),
)
specific_reason = Criterion(
    summary="A rule or choice naming a goal, feature or story as its reason, or a quality with no measurable target, fails the check, except a strategy naming the goal it approaches.",
    of=traced,
    text=(
        "Its reason is the criterion or measurable quality it keeps true; where none exists, the failure says to add one and have the user confirm it, or to delete the rule.",
        "A criterion or quality that too many rules name is warned, never failed, because a failure is silenced by moving references around.",
    ),
    tests=(
        F + "traceability/expected/check.txt::`serves` names trace.sells, a Goal",
        F + "traceability/expected/check.txt::`because` names trace.paying, a Feature",
        F + "traceability/expected/check.txt::, a Story",
        F + "traceability/expected/check.txt::`because` names trace.lost, a Problem",
        F
        + "traceability/expected/check.txt::`because` names trace.untargeted, a Quality with no measurable target",
        F
        + "traceability/expected/check.txt::a Scenario's `serves` names only a Criterion or Quality",
        F
        + "traceability/expected/check.txt::or add one and have the user confirm it, or delete the rule",
        F + "traceability/cases::check",
    ),
)
why_said = Criterion(
    summary="A rule or choice that says in no sentence why it holds fails the check, except a rule of the meta-code, which carries its own.",
    of=traced,
    tests=(
        F
        + "traceability/expected/check.txt::says no why: say how the requirement it names would fail without it",
        F + "traceability/expected/check.txt::25 says no why",
        F + "reasons/expected/check.txt::reasons.own_lines: says no why",
        F + "reasons/expected/show.txt::control.bounded",
        F + "reasons/cases::check",
        F + "clean/cases::check 0 check",
    ),
)
rejected_reasoned = Criterion(
    summary="A rejected option written without why it lost fails the check.",
    of=traced,
    tests=(
        F
        + "traceability/expected/check.txt::options[0] is a plain string: write Rejected(option, why) with why it lost, or reference the object",
        F
        + "traceability/expected/check.txt::options[1] is a Rejected with no why: say why it lost",
        F + "traceability/cases::check",
    ),
)
builtin_reasons = Criterion(
    summary="A project declares a rule of the meta-code with its parameters and exceptions alone and finds it resting on the quality it protects, while its own rule still needs a reason.",
    of=traced,
    tests=(
        F + "reasons/expected/check.txt::own_lines",
        F + "reasons/expected/show.txt::control.bounded",
    ),
)
carried_needs = Criterion(
    summary="Every project's requirements hold what this skill requires of any project, one quality for each, so a rule rests on one without the project restating it or asking its user.",
    of=traced,
    tests=(
        F + "reasons/expected/qualities.txt::control.machine_apart",
        F + "reasons/expected/check.txt::names control.under_control",
    ),
)
criteria_verified = Criterion(
    summary="A criterion with no test or manual check fails the check.",
    of=traced,
    tests=(F + "traceability/expected/check.txt::no test or manual check verifies it",),
)
unused_code_fails = Criterion(
    summary="A code file that no declared entry reaches fails the check, and `where` names the entry that reaches a used one.",
    of=traced,
    tests=(
        F + "used/expected/check.txt::nothing uses it",
        F + "used/expected/check.txt::web/outside/index.ts",
        F + "used/expected/check.txt::web/packages/ui/src/dead.ts",
        F + "used/expected/check.txt::glob matches no file",
        F + "used/expected/where-chain.txt::(the line of modules.tool)",
        F + "used/expected/where-alias.txt::web/shared/types.d.ts",
        F + "used/expected/where-declared.txt::`entries` of modules.web",
        F + "used/expected/where-unused.txt::nothing uses it",
    ),
)
intermediary_agents = Story(
    summary="Agent intermediaries distinct from end users",
    of=objects,
    user=users.user,
    situation=users.knowledge_change,
    want="Agent roles acting on a user's behalf to be modeled separately from end users while allowing stories to serve users, agents, or both.",
    so_that="Capabilities shared by people and agents avoid duplication while preserving who owns the outcome and where agent authority stops.",
)
agent_roles_checked = Criterion(
    summary="An Agent requires `acts_for` pointing to a User, and Story/Circumstance enforce matching user-agent pairs and reject missing callers.",
    of=intermediary_agents,
    tests=(
        F + "clean/expected/requirements-story.txt::as requirements.shopper",
        F + "broken/expected/check.txt::acts for none of the story's users",
        F + "broken/expected/check.txt::user and agent are both empty",
    ),
)
