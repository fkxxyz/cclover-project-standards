from ._meta import (
    Criterion,
    Constraint,
    Decision,
    Fact,
    Feature,
    Goal,
    Module,
    Quality,
    QualityKind,
    Rejected,
    Story,
    User,
)


class Part(Module):
    paths: tuple = ()

    def check(self):
        return []

    def owns(self, path):
        return max(
            (len(p) for p in self.paths if path == p or path.startswith(p + "/")),
            default=0,
        )


user = User(summary="A person using the app")
goal = Goal(summary="Keep the app fast")
fast = Quality(
    summary="Answers stay under a second",
    kind=QualityKind.PERF,
    target="Under one second",
    refines=goal,
)
feature = Feature(summary="Serving pages", serves=(goal,))
story = Story(
    summary="See a page",
    of=feature,
    user=user,
    want="Open a page",
    so_that="The shopper sees the shelves",
)
shown = Criterion(summary="The page shows", of=story, manual="Open the page")
fact = Fact(summary="A local file reads faster than a call")
constraint = Constraint(
    summary="Reads stay local",
    because=(fast,),
    why="A remote read would miss the one-second target.",
)
decision = Decision(
    summary="Reads come from one file",
    because=(constraint,),
    why="One file keeps every answer local and fast.",
    options=(
        Rejected(
            "Call a service",
            why="A call adds a network round trip to every answer.",
        ),
    ),
)
parent = Part(
    summary="The whole app",
    paths=(
        "src",
        "knowledge/views.py",
        "knowledge/views.ts",
        "knowledge/model.py",
        "knowledge/model.ts",
    ),
    satisfies=(story,),
)
child = Part(
    summary="The child page",
    paths=(
        "src/child.py",
        "knowledge/child_rule.py",
        "knowledge/child_rule.ts",
    ),
    parent=parent,
    satisfies=(story,),
)
bare = Part(
    summary="The bare part",
    paths=(
        "src/bare.py",
        "knowledge/bare_rule.py",
        "knowledge/bare_rule.ts",
    ),
    parent=parent,
)
leaf = Part(
    summary="The leaf part",
    paths=("src/leaf.py",),
    parent=bare,
)
