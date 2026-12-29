from .._meta import Guide, Point, Section, Step
from .. import guides
from ..requirements.features import governance
from ..requirements import users

environment = Guide(
    summary="Separating machine and deployment facts from a repository: what belongs to the machine, the untracked files and commit guard, and retrofitting an existing repository.",
    when=users.machine_fact,
    title="Environment",
    why=(
        "A repository is cloned by people and sessions that do not share your machine, so what is true only here (hosts, roles, disks) misleads or leaks elsewhere and stays in history once committed.",
        "Tracked files hold requirements and roles, untracked files hold local bindings, and a mechanism rather than memory keeps them apart because a rule only agents read is broken by the next session.",
        "The outcome: a clone carries nothing of any machine, while on the machine a fresh session finds what this place provides, checks each fact with one command, and runs deploy scripts without being told a host.",
    ),
    serves=(governance.routed_outside, governance.index_lean),
)

what_is_machines = Section(
    of=environment,
    summary="What is the machine's",
    items=(
        Point(
            "A statement is the machine's when it would be false in a clone that never ran here.",
            why="That keeps it out of Git without making it worth keeping, so it still passes the tests all knowledge passes before it is written.",
            see=lambda: guides.recording.what_stays,
            more=(
                "Identity belongs to the machine: a host, ssh alias, address, domain, account, or absolute path.",
                "State belongs to the machine: what runs or trades there, which instances exist, or whether a backup or timer is present.",
            ),
        ),
        Point(
            "Tracked files hold what a role requires and runs, never what its host is doing, naming the role or a placeholder such as `<live-host>` or `<data_root>`.",
            more=(
                "A gap in the product's own procedures (such as nothing making a backup) is the product's and stays.",
                "Hardware descriptions, role names, and identifiers other software reads as a format (such as a message field key) stay.",
            ),
        ),
    ),
)

the_files = Section(
    of=environment,
    summary="The files",
    items=(
        "A strong default: the names are free, the separation is not.",
        Point(
            "Route (tracked): a standard the briefing prints, saying that the files below exist, their language, when to read them, and what to do when a fact is missing.",
            see=lambda: guides.recording.placing,
        ),
        Point(
            "Index (`environment.md`, untracked): holds what this place provides and what is bound to each requirement, including roles, services, paths, resources, and known gaps.",
            more=(
                "It opens with which machine runs what and what can do damage if touched, because a session needs both before its first command.",
                "A fact lives in one place: a value a script reads lives only in the bindings, and the index says what it means and how to probe it.",
                "Every fact carries a probe; when probe and text disagree the probe wins and the text is corrected on the spot, because environment facts decay silently and an unprobed one is a guess.",
                "Where a value changes on its own, such as a version, a size or a list of what runs, write only the probe that prints it.",
                "History, measurements and how the software behaves are not bindings: they go to the project's records, manuals and debts.",
                "Ask the user for a missing fact and write what they tell you or you dig out in the same session, creating the index with the first fact dug out when none exists.",
                "Rewrite the entry a new fact changes and delete what it makes stale, since an index only appended to becomes a log that hides what matters.",
                "Past 6000 characters, the limit of every knowledge node, move detail into files split by the task that needs it, each with one line in the index.",
                "Where the project forbids writing, put the fact and its proposed home in the report instead.",
                "State where the index's one copy is recovered from, or that there is none.",
                "Where two environments must be equivalent (two operating systems, two hosts), a table lists what makes them so, each with a probe, and says what is separate on each side (user units, ssh config).",
            ),
        ),
        Point(
            "Bindings (`deploy.env`, untracked; `.example` listing every variable is tracked): holds the values scripts read, such as hosts, directories, and registry.",
            more=(
                "A script takes a value from its argument, then the environment, then the file; with none it stops and names the variable.",
                "There is no default, because which machine plays a role is the deployment's decision and a default is a machine's identity in the repository.",
                "One loader, sourced by every script, defines that order once.",
            ),
        ),
        Point(
            "Guard list (`bindings.txt`, untracked): holds every bound value with its placeholder.",
            more=(
                "One line per value, `value==>placeholder` (or `regex:...==>placeholder`), a longer value before its prefix, matching history-rewrite tools so the same list guards new commits and cleans old ones.",
                "A commit check refuses the listed values and the shapes every machine has (a home directory, a private address) in staged additions and in the commit message.",
                "Add a value to the list in the same step you add it to the index, then scan the tree once, because a cached verdict does not see an ignored list.",
                "List the specific value (a host name), not a short token that occurs elsewhere by accident or the shared domain that a required identifier is built on.",
                "If a required identifier still trips the check, stop and ask the user; do not edit the list or the check to get past it.",
            ),
        ),
        Point(
            "Reachability: ignored files reach no worktree or clone, so the project's bootstrap links them from the primary checkout, and the index says that this is their only copy.",
        ),
        Point(
            "Machine level: a document shared by several projects holds machine facts and points to a project's index, never recording the project's facts.",
            why="There is then one place to correct.",
        ),
    ),
)

retrofit = Section(
    of=environment,
    summary="Retrofit",
    opens="an existing repository has machine facts in its tracked files or history",
    items=(
        Step(
            "Scan the tree and the history for the shapes and the values you know.",
            how="What you find is the first guard list.",
        ),
        Step(
            "Choose the role names; create the index, the bindings with their example, the guard list, and the route."
        ),
        Step(
            "Replace the values in the current tree with roles or reads of the bindings.",
            how="Scripts lose their defaults.",
        ),
        Step("Install the check and confirm a full scan is clean."),
        Step(
            "Only then rewrite history with the same list, as an irreversible operation.",
            how="Quoted commit hashes are remapped and older ones resolved by a map.",
            see=lambda: guides.irreversible.irreversible,
        ),
    ),
)
