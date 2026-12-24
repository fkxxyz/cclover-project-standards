from ._meta import Criterion, Feature, Goal, Story, User

steady = Goal(summary="Changes to the project are not redone")
changer = User(summary="A person who has the project changed")
guiding = Feature(summary="Guiding a change", serves=(steady,))
ordered = Story(summary="A change is made in order", of=guiding, user=changer, want="Get a change", so_that="It is done once")
followed = Criterion(summary="An agent follows the guides", of=ordered, manual="Watch an agent make a change")
