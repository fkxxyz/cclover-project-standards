from ._meta import Criterion, Feature, Goal, Situation, Story, User

steady = Goal(summary="Stock stays right")
keeper = User(summary="A shopkeeper")
counting = Feature(summary="Counting stock", serves=(steady,))
count = Story(summary="Count the stock", of=counting, user=keeper, want="Count", so_that="Nothing runs out")
counted = Criterion(summary="The count is right", of=count, manual="Count a shelf")
busy = Situation(summary="An agent is about to count stock.")
