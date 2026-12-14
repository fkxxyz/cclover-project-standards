from .._meta import Fact, Situation

changing = Situation(summary="An agent is about to change anything.")
releasing = Situation(summary="An agent is about to cut a release.")

memory = Fact(summary="A later session lacks the memory that made the repair worth noticing.")
