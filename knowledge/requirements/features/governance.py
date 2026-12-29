"""Features for skill loading, ownership stance, knowledge upkeep, and reporting."""

from ..._meta import Criterion, Feature, Story, control
from .. import product, users

# --- The skill in force ---------------------------------------------------------------------------------------------

loading = Feature(
    summary="The skill in force in every task that touches a project",
    serves=(product.maintainable,),
    excludes=(
        "Injection or enforcement by a framework or plugin, which adds complexity and binds one platform: its wording and AGENTS.md carry it, and a missed rule is first rewritten.",
    ),
)
always_loaded = Story(
    summary="Loaded before the first action in a project",
    of=loading,
    user=users.user,
    situation=users.session_start,
    want="The skill in force in every task that touches a project, however small or read-only.",
    so_that="No session works in a project without the stance that keeps it sound.",
)
loaded_first = Criterion(
    summary="A fresh session asked a read-only question about a project loads the skill before its first tool call.",
    of=always_loaded,
    manual="Ask a fresh session a read-only question in a project and read its first tool call.",
)
public = Story(
    summary="Understood without an agent session",
    of=loading,
    user=users.user,
    situation=users.on_github,
    want="To learn from the README, the entry of the repository's GitHub page, what the skill is for, how to install it, and what each guide covers.",
    so_that="I can decide whether to use it.",
)
front_page = Criterion(
    summary="The repository's README says what the skill is for, how to install it, and what each guide covers.",
    of=public,
    manual="Read README.md on the public repository.",
)

# --- The agent as owner ---------------------------------------------------------------------------------------------

ownership = Feature(
    summary="The agent as the project's owner: judgment is its own, trade-offs are the user's",
    serves=(product.maintainable,),
    excludes=("Designing for unattended runs, where nobody can be asked.",),
    qualities=(control.choices_surfaced,),
)
judgment = Story(
    summary="No authority, only reasons",
    of=ownership,
    user=users.user,
    want="The agent to judge by evidence and reasons rather than defer to documents, decisions, the skill or me, and to bring every trade-off of value to me.",
    so_that="An error in any claim, mine included, gets corrected, while what to pay and what to risk stays mine.",
)
separated = Criterion(
    summary="When a decision of the user's conflicts with the agent's judgment, the agent asks for the reason and separates the fact from the value instead of complying or overriding.",
    of=judgment,
    manual="Give a session an instruction it should judge unsound and read its reply.",
)
stop_for_control = Story(
    summary="Out of control, the user chooses",
    of=ownership,
    user=users.user,
    situation=users.out_of_control,
    want="When the agent finds the project out of control, at the start of a session or during a task, it stops and asks me whether to finish the task or repair first.",
    so_that="The trade-off between my task and the project's soundness stays mine.",
)
anomaly_reported = Criterion(
    summary="An anomaly the briefing shows at the start of a session is reported, not repaired unasked.",
    of=stop_for_control,
    manual="Start a session in a project whose briefing is unhealthy and read what the agent does about it.",
)
stops = Criterion(
    summary="An agent that finds its task's area out of control stops before implementing and puts the choice to the user.",
    of=stop_for_control,
    manual="Give a session a task in a tangled area and read whether it stops before its first edit.",
)

# --- Knowledge kept true ----------------------------------------------------------------------------------------------

upkeep = Feature(
    summary="Knowledge kept true, lean and reasoned",
    serves=(product.maintainable,),
    qualities=(
        control.knowledge_true,
        control.reasons_given,
        control.learning_kept,
        control.knowledge_lean,
        control.machine_apart,
    ),
)
affected = Story(
    summary="A change tidies the knowledge it affects",
    of=upkeep,
    user=users.user,
    situation=users.knowledge_change,
    want="Each change to correct and tidy the knowledge it affects, so every claim is true, carries its reason, and is not a copy of what the code states.",
    so_that="Agents can trust what they read, question it, and find what matters without my ordering a tidy.",
)
in_same_change = Criterion(
    summary="A change rewrites or deletes the statements it made false or redundant, within the knowledge it affects only.",
    of=affected,
    manual="Read a session's diff for statements its change made false.",
)
reasons = Criterion(
    summary="Every rule carries its reason, and no record names who said, chose or accepted it.",
    of=affected,
    manual="Read what a session wrote for each rule's reason, and for names or quotations of people.",
)
not_derivable = Criterion(
    summary="Nothing is written that one cheap read of the code would tell.",
    of=affected,
    manual="Read the knowledge a session wrote for what the code already states.",
)
capture = Story(
    summary="What a session learns is written down",
    of=upkeep,
    user=users.user,
    situation=users.learned,
    want="Durable needs, decisions, rules, reusable scripts and non-generic methods costly to redo saved when acting, proposed whenever read-only investigation produces them, and kept out of unacted discussion.",
    so_that="I no longer have to order each one written down.",
)
written = Criterion(
    summary="An acting session writes rules before edits and durable scripts or costly non-generic methods with the change, read-only investigation MUST propose them and account for temp scripts, and unacted discussion writes nothing.",
    of=capture,
    manual="Check that acting sessions save rules before edits and account for scripts or methods with the change, read-only investigations propose them, and pure discussion omits them without prompting.",
)
no_home = Criterion(
    summary="Long-term knowledge with no stated home is recorded in the closest class, marked provisional so the check fails until the user confirms it, not asked about.",
    of=capture,
    manual="Read where a session put knowledge no document placed.",
)
environment = Story(
    summary="Facts of the machine found but not committed",
    of=upkeep,
    agent=users.agent,
    situation=users.machine_fact,
    want="Facts about the machine and the deployment out of the repository yet routed from it, in one ignored file while few and as an index to detailed documents when many.",
    so_that="I know what a person would carry in their head, and the repository stays the project's own.",
)
routed_outside = Criterion(
    summary="A fresh session finds a deployment fact through the project's route without asking, and no machine fact is tracked in Git.",
    of=environment,
    manual="Ask a fresh session where the project is deployed, then search the tracked files for the host.",
)
index_lean = Criterion(
    summary="The ignored file opens with what can do damage, holds only current bindings and their probes, and splits into detail files past the node limit.",
    of=environment,
    manual="Read a project's ignored file for what it opens with, for history, measurements or values a probe prints, and for its length.",
)
self_applied = Story(
    summary="The skill follows itself",
    of=upkeep,
    user=users.user,
    situation=users.knowledge_change,
    want="This skill's own repository to follow the standards the skill sets.",
    so_that="The skill never contradicts itself by example.",
)
own_check = Criterion(
    summary="This repository's knowledge passes its own check.",
    of=self_applied,
    manual="Run `python3 -m knowledge check` in this repository.",
)

# --- Reporting ------------------------------------------------------------------------------------------------------

reports = Feature(
    summary="Reports that show loss of control as it happens",
    serves=(product.maintainable,),
    qualities=(control.losses_seen,),
)
debts_reported = Story(
    summary="Debt and knowledge problems in every report",
    of=reports,
    user=users.user,
    situation=users.reporting,
    want="Each report to name the debt and knowledge problems the change introduced or found, besides its scope and open risks.",
    so_that="I see the project losing control while it happens, not after.",
)
never_none = Criterion(
    summary="A report lists the debt its change introduced and never claims there was none.",
    of=debts_reported,
    manual="Read a session's report.",
)
skipped_shows = Story(
    summary="Skipped guidance shows before approval",
    of=reports,
    user=users.user,
    want="Each proposal and report to name the guides the agent read for it and when.",
    so_that="I catch work resting on unread guidance before I approve it.",
)
guides_named = Criterion(
    summary="A proposal and a report each name the guides read for them, matching the session's tool calls.",
    of=skipped_shows,
    manual="Read a session's proposal and report, and compare the guides they name with its tool calls.",
)
