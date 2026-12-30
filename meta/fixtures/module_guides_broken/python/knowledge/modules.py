from ._meta import (
    Actor,
    Concept,
    Constraint,
    Criterion,
    Debt,
    Decision,
    EveryPathHasPart,
    Fact,
    Feature,
    Goal,
    GovernanceKind,
    Module,
    Node,
    Placement,
    Problem,
    Quality,
    Rejected,
    Scenario,
    Section,
    Source,
    Standard,
    Story,
    Strategy,
    Term,
    User,
)


class DirModule(Module):
    prefix: str

    def check(self):
        return []

    def owns(self, path: str) -> int:
        return len(self.prefix) if path.startswith(self.prefix) else 0


class DevActor(Actor):
    def check(self):
        return []


blind = Problem(summary="Large modules lack guides")
direct = Quality(summary="Direct lookup", target="Under two queries")
fact = Fact(summary="Checks run on every commit")
no_deps = Constraint(summary="Standard library only", because=(direct,))
goal = Goal(summary="Keep modules navigable", solves=(blind,))
user = User(summary="Operator")
feat = Feature(summary="Core", serves=(goal,))
story = Story(
    summary="Run core",
    of=feat,
    user=user,
    want="Run core reliably",
    so_that="Work completes",
)
crit = Criterion(summary="Core works", of=story, manual="Run core")
std = Standard(
    summary="Read guide",
    rule="Read the guide first.",
    because=(direct,),
    kind=GovernanceKind.WORKFLOW,
)
kn_std = Standard(
    summary="Keep knowledge checked",
    rule="Keep checks green.",
    because=(direct,),
    kind=GovernanceKind.KNOWLEDGE,
)
layout = Placement(
    summary="Source lives under src/",
    path="src/",
    because=(direct,),
)
actor = DevActor(summary="Operator")
strat = Strategy(summary="Check guides", because=(goal, no_deps, direct))
concept = Concept(summary="Verify refs", rule="Cite real paths.", because=(direct,))
dec = Decision(
    summary="Keep default threshold",
    because=(fact, crit),
    options=(Rejected("No gate", why="Guides would be skipped."),),
)
big = DirModule(
    summary="Big module with no guide",
    prefix="src/big/",
    because=(concept, strat, dec),
    satisfies=(direct, story),
)
prose_only = DirModule(
    summary="Module with prose-only guide",
    prefix="src/prose_only/",
    satisfies=(story,),
    entries=("src/prose_only/**",),
)
bad_refs = DirModule(
    summary="Module with broken code references",
    prefix="src/bad_refs/",
    satisfies=(story,),
    entries=("src/bad_refs/**",),
)
other = DirModule(
    summary="Separate module",
    prefix="src/other/",
    satisfies=(story,),
    entries=("src/other/**",),
)
flow = Scenario(summary="Core runs", involves=(actor, big), serves=(crit,))
node = Node(summary="Host", runs=(big,))
debt = Debt(summary="Add guide", concerns=(big,))
term = Term(summary="Guide: sections attached to a module")

prose_section = Section(
    summary="Overview",
    of=prose_only,
    items=("Only prose with no code reference.",),
)
bad_section = Section(
    summary="Broken code map",
    of=bad_refs,
    items=(
        Source("src/bad_refs/missing.py", "Missing file"),
        Source("src/bad_refs/app.py", "Wrong symbol", symbol="ghost_fn"),
        Source("src/bad_refs/", "Symbol on directory", symbol="real_fn"),
        Source("src/other/other.py", "File outside module"),
        Source("src/bad_refs/app.py"),
    ),
)
paths_guarded = EveryPathHasPart(
    summary="Top-level paths belong to a module",
    exclude=("knowledge/**",),
)
