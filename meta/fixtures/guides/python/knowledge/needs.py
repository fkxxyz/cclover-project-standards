from ._meta import Agent, Criterion, Feature, Goal, Story, User

steady = Goal(summary="Changes to the project are not redone")
changer = User(summary="A person who has the project changed")
guiding = Feature(summary="Guiding a change", serves=(steady,))
ordered = Story(summary="A change is made in order", of=guiding, user=changer, want="Get a change", so_that="It is done once")
followed = Criterion(summary="An agent follows the guides", of=ordered, manual="Watch an agent make a change")
assistant = Agent(summary="An assistant changing the project for them", acts_for=changer)
helped = Story(summary="The assistant makes a change in order", of=guiding, agent=assistant, want="Make a change", so_that="It is done once")
helped_followed = Criterion(summary="The assistant keeps the order", of=helped, manual="Watch the assistant make a change")
told = Story(summary="The assistant reports a change", of=guiding, agent=assistant, want="Report a change", so_that="It is understood once")
told_read = Criterion(summary="The report is read once", of=told, manual="Read the report")
