from ._meta import (
    Actor,
    Concept,
    Constraint,
    Criterion,
    Debt,
    Decision,
    DirectoryFileLimit,
    EveryFileIsDocument,
    EveryPathHasPart,
    Evidence,
    Fact,
    Feature,
    FileLineLimit,
    Goal,
    GovernanceKind,
    Module,
    Node,
    Oversize,
    Rejected,
    Page,
    Problem,
    Quality,
    Scenario,
    Situation,
    Standard,
    Story,
    Strategy,
    Term,
    User,
)


class CodeDir(Module):
    def check(self):
        return []

    def owns(self, path: str) -> int:
        return 3 if path.startswith("src/") else 0


class BrokenWarn(Module):
    def check(self):
        return []

    def warn(self):
        raise ValueError("boom")


class UserActor(Actor):
    def check(self):
        return []


bloat = Problem(summary="Files and folders grow without bound")
fast = Quality(summary="Checks stay fast", target="Under 1 second")
used = Situation(summary="An agent checks the repository")
measured = Evidence(summary="A measurement and the notes beside it", material="docs/measured.md")
one_file = Fact(summary="One file keeps distribution simple")
no_deps = Constraint(
    summary="Standard library only",
    because=(fast,),
    why="A dependency outside the standard library would slow every check and ship with the product.",
)
goal = Goal(summary="Keep structure bounded", solves=(bloat,))
developer = User(summary="A person who grows the code")
bounding = Feature(summary="Bounding the structure", serves=(goal,))
bounded = Story(summary="Grow without bloat", of=bounding, user=developer, want="Be told of bloat", so_that="Changes stay small")
told = Criterion(summary="Bloat fails the check", of=bounded, manual="Grow a file past the limit")
rule = Standard(
    summary="Bounded",
    rule="Run checks before commit.",
    because=(fast,),
    why="A check before commit finds growth before a later session has to hold it all.",
    kind=GovernanceKind.KNOWLEDGE,
)
user = UserActor(summary="Developer")
strategy = Strategy(
    summary="Enforce limits in the gate",
    because=(goal, no_deps, fast),
    why="The gate enforces the limits so no change waits for a reviewer to notice growth.",
)
practice = Concept(
    summary="Keep modules small",
    rule="Split large modules.",
    because=(fast,),
    why="A module over the limit is split before a reader has to hold it all.",
)
catch_all = Concept(
    summary="Everything is kept in one place",
    rule="Keep one place.",
    because=(told,),
    why="Two places holding the same rule drift apart, so the rule is kept in one.",
)
first_rule = Standard(
    summary="First",
    rule="Keep one place.",
    because=(catch_all,),
    why="A rule kept in one place is read once instead of in each file that repeats it.",
)
second_rule = Standard(
    summary="Second",
    rule="Keep one place.",
    because=(catch_all,),
    why="A rule kept in one place is read once instead of in each file that repeats it.",
)
third_rule = Standard(
    summary="Third",
    rule="Keep one place.",
    because=(catch_all,),
    why="A rule kept in one place is read once instead of in each file that repeats it.",
)
area = CodeDir(summary="Application code", because=(practice, strategy, measured), satisfies=(fast, bounded), entries=("src/**",))
raising_warn = BrokenWarn(summary="Broken warn hook", satisfies=(bounded,))
flow = Scenario(summary="Check runs", involves=(user, area), serves=(told,))
node = Node(summary="Workstation", runs=(area,))
decided_long = Decision(
    summary="Single file kept for packaging",
    because=(one_file, told),
    why="One file keeps distribution simple, so a second file would cost a packaging step.",
    options=(
        Rejected("Split", why="A split loses the single-file package the tool installs."),
    ),
)
stale_decision = Decision(
    summary="Old exemption",
    because=(one_file, told),
    why="The file is already within the limit, so the exemption it holds would hide nothing.",
    options=(
        Rejected(
            "None",
            why="Without the exemption the file would fail the limit it is already within.",
        ),
    ),
)
decided_flat = Decision(
    summary="Flat plugin folder by convention",
    because=(one_file, told),
    why="The loader reads every plugin by its path in one flat folder.",
    options=(
        Rejected(
            "Nested",
            why="A nested folder hides the plugins the loader reads by name.",
        ),
    ),
)
split_indebted = Debt(summary="Split src/indebted.py", concerns=(area,))
split_flat = Debt(summary="Group flat_indebted by domain", concerns=(area,))
term = Term(summary="Entry: a direct child file or directory")
readme = Page(path="README.md", when=used, title="Limits", summary="Fixture readme")

file_lines = FileLineLimit(
    summary="Python files stay bounded",
    globs=("src/**/*.py",),
    whitelist={
        "src/decided.py": decided_long,
        "src/indebted.py": Oversize(split_indebted, 850),
        "src/bad_exempt.py": "convenient",
        "src/small.py": Oversize(split_indebted, 10),
        "src/gone.py": stale_decision,
        "src/g*.py": Oversize(split_indebted, 900),
        "src/grown.py": Oversize(split_indebted, 820),
        "src/hard.py": Oversize(decided_long, 810),
        "src/shrunk.py": Oversize(split_indebted, 850),
        "src/uncounted.py": split_indebted,
    },
)
dir_entries = DirectoryFileLimit(
    summary="Directories stay bounded",
    exclude=("knowledge/**",),
    whitelist={
        "flat_decided": decided_flat,
        "flat_indebted": split_flat,
    },
)
docs_guarded = EveryFileIsDocument(
    summary="Markdown files stay registered unless whitelisted with a reason",
    whitelist={
        "excluded/**": decided_flat,
        "docs/decided.md": decided_long,
        "docs/indebted.md": split_indebted,
        "docs/bad.md": "convenient",
        "docs/missing.md": stale_decision,
    },
)
paths_guarded = EveryPathHasPart(
    summary="Tracked top-level paths belong to a module",
    exclude=("knowledge/**", "README.md", "docs/**", "excluded/**", "flat_soft/**"),
    whitelist={
        "flat_decided": decided_flat,
        "flat_indebted": split_flat,
    },
)
