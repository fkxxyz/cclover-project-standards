from ._meta import Guide, Rule, Section, Situation

working = Situation(summary="An agent works here.")
nested = Guide(summary="Holds a tuple inside its items.", title="Nested", when=working)
steps = Section(summary="Steps", of=nested, items=("Look.", ("Then act.", "Then stop.")))


class Printed(Rule):
    """The guide is printed by a project's own check."""

    class_reason = "A project may measure what a guide prints."

    def check(self):
        return [] if nested.markdown() else ["prints nothing"]


printed = Printed(summary="The guide prints.")
