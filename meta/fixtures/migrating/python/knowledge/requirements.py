from ._meta import Criterion, Fact, Quality

fast = Quality(summary="A page answers quickly")
one_minute = Criterion(summary="No reader needs rows finer than one minute", provisional=True)
searches_miss = Fact(summary="A search finds only what one thought to look for", provisional=True)
one_line = Fact(summary="The history is read one line per commit", provisional=True)
