from ._meta import Guide, Module, Quality, Rule, Section, Situation

working = Situation(summary="An agent works here.")
measured = Quality(summary="What a guide prints is measured", target="Every guide")


class Part(Module):
    def check(self):
        return []


part = Part(summary="Prints the guides", satisfies=(measured,))
nested = Guide(summary="Holds a tuple inside its items.", title="Nested", when=working, serves=(measured,))
steps = Section(summary="Steps", of=nested, items=("Look.", ("Then act.", "Then stop.")))


class Printed(Rule):
    """The guide is printed by a project's own check."""

    def check(self):
        return [] if nested.markdown() else ["prints nothing"]


printed = Printed(
    summary="The guide prints.",
    because=(measured,),
    why="A guide whose own rendering fails is caught by the project's check before any reader opens it.",
)
