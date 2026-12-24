from ._meta import Criterion, Fact, Feature, Quality, Story, User
from .architecture import goals

fast = Quality(summary="A page answers quickly")
one_minute = Criterion(summary="No reader needs rows finer than one minute", provisional=True, manual="Read the finest row")
searches_miss = Fact(summary="A search finds only what one thought to look for", provisional=True)
one_line = Fact(summary="The history is read one line per commit", provisional=True)
shopper = User(summary="A person buying from the shop")
selling = Feature(summary="Buying goods", serves=(lambda: goals.sell,))
order = Story(summary="Order goods", of=selling, user=shopper, want="Order goods", so_that="The goods arrive")
ordered = Criterion(summary="An order is recorded", of=order, manual="Place an order and read it back")
