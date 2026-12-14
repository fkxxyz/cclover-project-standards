# Environment

Read when setting up or extending a project's environment knowledge, adding a host, path, address or domain, writing
a script that needs one, or removing a machine's identity from a repository that already carries it.

## Why

A repository is cloned by people and sessions that do not share your machine. What is true only here (where it runs,
which host plays which role, which disk holds the data) helps the next session on this machine and misleads or leaks
everywhere else; once committed it also stays in history. So tracked files hold requirements and roles, a few untracked
files hold what is bound to them here, and a mechanism rather than memory keeps the two apart: a rule only agents read
is broken by the next session that does not recall it.

## Outcome

A clone carries nothing of any machine. On the machine, a fresh session finds what this place provides, checks each
fact with one command, and runs the deploy scripts without being told a host.

## What is the machine's

A statement is the machine's when it would be false in a clone that never ran here: identity (a host, ssh alias, address,
domain, account, absolute path) and state (what runs or trades there, which instances exist, whether a backup or timer is
present, what happened on a given day). Tracked files hold what a role **requires** and runs, never what its host **is
doing**; a gap in the product's own procedures ("nothing makes a backup") is the product's and stays. Hardware
descriptions, role names and identifiers other software reads as a format (a message field key) stay. Tracked files name
the role or a placeholder (`<live-host>`, `<data_root>`).

## The files

A strong default; the names are free, the separation is not.

| File | Holds | Tracked |
|---|---|---|
| Route: a standard the briefing prints | that the files below exist, their language, when to read them, what to do when a fact is missing | yes |
| Index (`environment.md`) | what this place provides and what is bound to each requirement: roles, services, paths, resources, known gaps | no |
| Bindings (`deploy.env`) | the values scripts read: hosts, directories, registry | no; the `.example` listing every variable is |
| Guard list (`bindings.txt`) | every bound value with its placeholder | no |

**Index.** A fact lives in one place: a value a script reads lives only in the bindings, and the index says what it
means and how to probe it. Every fact carries a probe; when probe and text disagree the probe wins and the text is
corrected on the spot, because environment facts decay silently and an unprobed one is a guess. A missing fact is asked
of the user, and what they tell you or you dig out is written in the same session. Where the project forbids writing, put the fact and its proposed home in the report instead; where no index exists, the first fact dug out creates it. State where its one copy is
recovered from, or that there is none. Where two environments must be equivalent (two operating systems, two hosts),
a table lists what makes them so, each with a probe, and says what is separate on each side (user units, ssh config).

**Bindings.** A script takes a value from its argument, then the environment, then the file; with none it stops and
names the variable. There is no default, because which machine plays a role is the deployment's decision and a default
is a machine's identity in the repository. One loader, sourced by every script, defines that order once.

**Guard list.** One line per value, `value==>placeholder` (or `regex:...==>placeholder`), a longer value before its
prefix. That is the format history-rewrite tools read, so the same list guards new commits and cleans old ones. A commit
check refuses the listed values and the shapes every machine has (a home directory, a private address) in staged
additions and in the commit message. A value added to the index is added to the list in the same step, then the tree is
scanned once, because a cached verdict does not see an ignored list. List the specific value (a host name), not a
short token that occurs elsewhere by accident or the shared domain that a required identifier is built on. If a
required identifier still trips the check, stop and ask the user; do not edit the list or the check to get past it.

**Reachability.** Ignored files reach no worktree or clone: the project's bootstrap links them from the primary
checkout, and the index says that this is their only copy.

**Machine level.** A document shared by several projects holds machine facts and points to a project's index; it never
records the project's facts, so there is one place to correct.

## Retrofit

1. Scan the tree and the history for the shapes and the values you know. What you find is the first guard list.
2. Choose the role names; create the index, the bindings with their example, the guard list and the route.
3. Replace the values in the current tree with roles or reads of the bindings; scripts lose their defaults.
4. Install the check and confirm a full scan is clean.
5. Only then rewrite history with the same list, as an irreversible operation (`references/irreversible.md`); quoted
   commit hashes are remapped and older ones resolved by a map.
