from ._meta import Concept
from .views import decision, fact, fast, story

rule_a = Concept(
    summary="The app reads once",
    rule="The app reads src/app.py once.",
    because=(decision,),
    why="Reading it twice would miss the one-second target.",
)
rule_b = Concept(
    summary="The app writes once",
    rule="The app writes src/app.py once.",
    because=(fast,),
    why="Two writers would disagree about what the app shows.",
)
rule_c = Concept(
    summary="The app logs through one mechanism",
    rule="The app logs src/app.py.",
    because=(fact,),
    why="The fact holds without any requirement of its own.",
)
rule_d = Concept(
    summary="The app checks through the decision",
    rule="The app verifies src/app.py.",
    because=(fact, decision),
    why="The decision keeps the target even when the fact alone does not.",
)

rule_e = Concept(
    summary="The app checks the page fast",
    rule="The app checks src/app.py for the page.",
    because=(story, fast),
    why="The page and the target both decide how the check runs.",
)
rule_f = Concept(
    summary="The app shows the page fast",
    rule="The app serves src/app.py for the page.",
    because=(story, fast),
    why="The page and the target both decide what the app serves.",
)
