import time

from ._meta import Concept, Debt, Decision, EveryTestIsReferenced, Module, Placement, Rule, Scenario, Term


class Probe(Module):
    how: str

    def check(self):
        if self.how == "raise":
            raise ValueError("boom")
        if self.how == "sleep":
            time.sleep(2)
        return ["the code disagrees"] if self.how == "fail" else []


class Bare(Rule):
    def check(self):
        return []

    def detail(self):
        return ["old"]


class Noted(Term):
    about: object


one = Term(summary="Bound to two names")
two = one
debt = Debt(summary="Names an object nothing binds", concerns=(Term(summary="Reachable only through the debt"),))
bare = Bare(summary="A rule whose class gives no reason and which names none")
idle = Concept(summary="No module follows it and it gives no reason", rule="Nothing obeys this.", because=())
lonely = Decision(summary="Nothing rests on it", because=(), options=(), tests=("tests/missing.py", "HAND.md"))
first = Decision(summary="Rests on the second", because=[], options=())
second = Decision(summary="Rests on the first", because=[first], options=())
first.because.append(second)
failing = Probe(summary="Disagrees with the code", how="fail")
raising = Probe(summary="Raises", how="raise")
slow = Probe(summary="Takes too long", how="sleep")
fine = Probe(summary="Agrees", how="ok", parent=failing)
whole = Probe(summary="A whole", how="ok")
inside = Probe(summary="Its part, wrongly the whole's dependency's user", how="ok", parent=whole, depends_on=(whole,))
home = Probe(summary="Holds a part that reaches outside it", how="ok")
away = Probe(summary="Another whole", how="ok")
deep = Probe(summary="Reaches into away without home saying so", how="ok", parent=home, depends_on=(away,))
left = Probe(summary="Depends on right", how="ok")
right = Probe(summary="Depends on left", how="ok", depends_on=(left,))
left.depends_on = (right,)
noted = Noted(summary="Holds an object in a field its class gives no relation", about=whole)
stray = Scenario(summary="Involves no module", involves=())
misplaced_scenario = Scenario(summary="Serves a module instead of a requirement", involves=(whole,), serves=(whole,))
all_tests = EveryTestIsReferenced(summary="Every test file is referenced", because=(whole,), glob="tests/**/test_*.py")
missing_place = Placement(summary="Points to a missing folder", path="missing_dir", because=(whole,))
