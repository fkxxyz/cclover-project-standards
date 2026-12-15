from ._meta import Agent, Criterion, Feature, Story, User
from .faults import whole

who = User(summary="Someone")
other = User(summary="Someone else")
wrong_agent = Agent(summary="Acts for another user", acts_for=other)
empty_agent = Agent(summary="Acts for nobody", acts_for=())
adrift = Feature(summary="Serves no goal")
placed = Feature(summary="Names a module", parent=adrift, qualities=(whole,))
bare = Story(summary="Has no criterion", of=placed, user=who, want="Something", so_that="A reason")
mismatch = Story(summary="Mismatched caller", of=placed, user=who, agent=wrong_agent, want="Something", so_that="A reason")
nobody = Story(summary="Has no caller", of=placed, want="Something", so_that="A reason")
loose = Criterion(summary="Belongs to no story and is not provisional", tests=("tests/none.py::missing", "no-separator"))
