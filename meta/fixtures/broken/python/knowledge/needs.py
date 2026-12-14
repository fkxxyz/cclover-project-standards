from ._meta import Criterion, Feature, Story, User
from .faults import whole

who = User(summary="Someone")
adrift = Feature(summary="Serves no goal")
placed = Feature(summary="Names a module", parent=adrift, qualities=(whole,))
bare = Story(summary="Has no criterion", of=placed, user=who, want="Something", so_that="A reason")
loose = Criterion(summary="Belongs to no story and is not provisional", tests=("tests/none.py::missing", "no-separator"))
