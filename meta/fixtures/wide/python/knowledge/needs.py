from ._meta import Criterion, Feature, Goal, Situation, Story, User

steady = Goal(summary="The shop stays open for its buyers")
buyer = User(summary="A person buying from the shop")
running = Situation(summary="The shop is serving its buyers.")
serving = Feature(summary="Serving buyers from every shop instance", serves=(steady,))
open_shop = Story(
    summary="Open the shop in one step",
    of=serving,
    user=buyer,
    situation=running,
    want="Open the shop in one step",
    so_that="Buyers reach the shelves at once",
)
opened = Criterion(
    summary="The shop answers on its address",
    of=open_shop,
    manual="Open the shop and load its page",
)
chaining = Feature(summary="Reaching the shelves through the chain of instances", serves=(steady,))
story_01 = Story(
    summary="Story 01 of the chain",
    of=chaining,
    user=buyer,
    situation=running,
    want="Instance 01 reaches the shelf through the chain of 01 steps the entry file walks down to the leaf, so every hop reports the shelf it reached and the answer it gave there, and no reader of the chain guesses which file reached the leaf.",
    so_that="The chain reports the shelf each hop reached.",
)
story_02 = Story(
    summary="Story 02 of the chain",
    of=chaining,
    user=buyer,
    situation=running,
    want="Instance 02 reaches the shelf through the chain of 02 steps the entry file walks down to the leaf, so every hop reports the shelf it reached and the answer it gave there, and no reader of the chain guesses which file reached the leaf.",
    so_that="The chain reports the shelf each hop reached.",
)
story_03 = Story(
    summary="Story 03 of the chain",
    of=chaining,
    user=buyer,
    situation=running,
    want="Instance 03 reaches the shelf through the chain of 03 steps the entry file walks down to the leaf, so every hop reports the shelf it reached and the answer it gave there, and no reader of the chain guesses which file reached the leaf.",
    so_that="The chain reports the shelf each hop reached.",
)
story_04 = Story(
    summary="Story 04 of the chain",
    of=chaining,
    user=buyer,
    situation=running,
    want="Instance 04 reaches the shelf through the chain of 04 steps the entry file walks down to the leaf, so every hop reports the shelf it reached and the answer it gave there, and no reader of the chain guesses which file reached the leaf.",
    so_that="The chain reports the shelf each hop reached.",
)
story_05 = Story(
    summary="Story 05 of the chain",
    of=chaining,
    user=buyer,
    situation=running,
    want="Instance 05 reaches the shelf through the chain of 05 steps the entry file walks down to the leaf, so every hop reports the shelf it reached and the answer it gave there, and no reader of the chain guesses which file reached the leaf.",
    so_that="The chain reports the shelf each hop reached.",
)
story_06 = Story(
    summary="Story 06 of the chain",
    of=chaining,
    user=buyer,
    situation=running,
    want="Instance 06 reaches the shelf through the chain of 06 steps the entry file walks down to the leaf, so every hop reports the shelf it reached and the answer it gave there, and no reader of the chain guesses which file reached the leaf.",
    so_that="The chain reports the shelf each hop reached.",
)
story_07 = Story(
    summary="Story 07 of the chain",
    of=chaining,
    user=buyer,
    situation=running,
    want="Instance 07 reaches the shelf through the chain of 07 steps the entry file walks down to the leaf, so every hop reports the shelf it reached and the answer it gave there, and no reader of the chain guesses which file reached the leaf.",
    so_that="The chain reports the shelf each hop reached.",
)
story_08 = Story(
    summary="Story 08 of the chain",
    of=chaining,
    user=buyer,
    situation=running,
    want="Instance 08 reaches the shelf through the chain of 08 steps the entry file walks down to the leaf, so every hop reports the shelf it reached and the answer it gave there, and no reader of the chain guesses which file reached the leaf.",
    so_that="The chain reports the shelf each hop reached.",
)
story_09 = Story(
    summary="Story 09 of the chain",
    of=chaining,
    user=buyer,
    situation=running,
    want="Instance 09 reaches the shelf through the chain of 09 steps the entry file walks down to the leaf, so every hop reports the shelf it reached and the answer it gave there, and no reader of the chain guesses which file reached the leaf.",
    so_that="The chain reports the shelf each hop reached.",
)
story_10 = Story(
    summary="Story 10 of the chain",
    of=chaining,
    user=buyer,
    situation=running,
    want="Instance 10 reaches the shelf through the chain of 10 steps the entry file walks down to the leaf, so every hop reports the shelf it reached and the answer it gave there, and no reader of the chain guesses which file reached the leaf.",
    so_that="The chain reports the shelf each hop reached.",
)
story_11 = Story(
    summary="Story 11 of the chain",
    of=chaining,
    user=buyer,
    situation=running,
    want="Instance 11 reaches the shelf through the chain of 11 steps the entry file walks down to the leaf, so every hop reports the shelf it reached and the answer it gave there, and no reader of the chain guesses which file reached the leaf.",
    so_that="The chain reports the shelf each hop reached.",
)
story_12 = Story(
    summary="Story 12 of the chain",
    of=chaining,
    user=buyer,
    situation=running,
    want="Instance 12 reaches the shelf through the chain of 12 steps the entry file walks down to the leaf, so every hop reports the shelf it reached and the answer it gave there, and no reader of the chain guesses which file reached the leaf.",
    so_that="The chain reports the shelf each hop reached.",
)
