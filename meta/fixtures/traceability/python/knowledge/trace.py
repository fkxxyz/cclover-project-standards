from ._meta import (
    Agent,
    Concept,
    Constraint,
    Criterion,
    Decision,
    Fact,
    Feature,
    Generated,
    Goal,
    Guide,
    Module,
    Page,
    Placement,
    Problem,
    Quality,
    Rejected,
    Rule,
    Scenario,
    Situation,
    Standard,
    Story,
    Strategy,
    User,
)


class Part(Module):
    def check(self):
        return []


class Kept(Rule):
    def check(self):
        return []


class Rendered(Generated):
    def render(self):
        return "x\n"


# requirements
lost = Problem(summary="Work gets built for nobody")
orphan = Problem(summary="Nothing answers this problem")
sells = Goal(summary="Everything built is wanted", solves=(lost,))
dream = Goal(summary="A goal nothing delivers")
refined = Goal(summary="A goal only a quality refines")
who = User(summary="Someone")
buying = Feature(summary="Buying", serves=(sells,))
paying = Feature(summary="Paying", parent=buying)
empty = Feature(summary="A leaf feature nobody asked for", parent=buying)
pay = Story(summary="Pay", of=paying, user=who, want="Something", so_that="A reason")
pay_seen = Criterion(summary="The payment shows", of=pay, manual="Look at it")
unverified = Criterion(summary="Nothing verifies this", of=pay)
unmet = Story(summary="Refund, which only the feature's module answers for", of=paying, user=who, want="Something", so_that="A reason")
unmet_seen = Criterion(summary="The refund shows", of=unmet, manual="Look at it")
maybe = Story(summary="A story an agent guessed", provisional=True, of=paying, user=who, want="Something", so_that="A reason")
maybe_seen = Criterion(summary="The guess shows", provisional=True, of=maybe, manual="Look at it")
helper = Agent(summary="An assistant for someone", acts_for=who)
guided = Story(summary="A guide leads the agent to it", of=paying, agent=helper, want="Something", so_that="A reason")
guided_seen = Criterion(summary="The guided one shows", of=guided, manual="Look at it")
paged = Story(summary="A page leads the agent to it through a criterion", of=paying, agent=helper, want="Something", so_that="A reason")
paged_seen = Criterion(summary="The paged one shows", of=paged, manual="Look at it")
unguided = Story(summary="Nothing leads the agent to it", of=paying, agent=helper, want="Something", so_that="A reason")
unguided_seen = Criterion(summary="The unguided one shows", of=unguided, manual="Look at it")
unguided_guess = Story(summary="Nothing leads the agent to this guess", provisional=True, of=paying, agent=helper, want="Something", so_that="A reason")
unguided_guess_seen = Criterion(summary="The unguided guess shows", provisional=True, of=unguided_guess, manual="Look at it")
speed = Quality(summary="Answers are quick", target="Under 1 second")
broad = Quality(summary="Changes are safe", target="No surprise", refines=refined)
narrow = Quality(summary="Names are safe", target="No typo ships", refines=broad)
narrower = Quality(summary="Fields are safe", target="No bad field ships", refines=narrow)
unsat = Quality(summary="Nobody keeps it safe at rest", target="Encrypted")
untargeted = Quality(summary="Something nobody measured")
fact = Fact(summary="Water is wet")

# choices grounded: directly, through a chain of decisions, through a constraint, past an unconfirmed reason, out of a cycle
d_story = Decision(summary="Rests on a story", because=(pay,), options=())
d_chain = Decision(summary="Rests on a decision that rests on a story", because=(d_story,), options=())
limit = Constraint(summary="A limit a story sets", because=(pay,))
d_limit = Decision(summary="Rests on a constraint that rests on a story", because=(limit,), options=())
d_criterion = Decision(summary="Rests on a criterion", because=(pay_seen,), options=())
d_quality = Decision(summary="Rests on a quality", because=(speed,), options=())
d_feature = Decision(summary="Rests on a feature", because=(paying,), options=())
d_mixed = Decision(summary="Rests on a guess and on a story", because=(maybe, pay), options=())
exit_b = Concept(summary="The cycle's way out", rule="Follow it.", because=(pay,))
exit_a = Concept(summary="In a cycle with a way out", rule="Follow it.", because=(exit_b,))
exit_b.because = (exit_a, pay)

# choices that reach no confirmed requirement
d_goal = Decision(summary="Rests on a goal alone", because=(sells,), options=())
d_fact = Decision(summary="Rests on a fact and a problem", because=(fact, lost), options=())
d_none = Decision(summary="Gives nothing", because=(), options=())
d_guess = Decision(summary="Rests on guesses alone", because=(maybe_seen, maybe), options=())
d_over_guess = Decision(summary="Rests on a decision that rests on guesses", because=(d_guess,), options=())
ring_a = Concept(summary="One half of a ring", rule="Follow it.", because=())
ring_b = Concept(summary="The other half of a ring", rule="Follow it.", because=(ring_a,))
ring_a.because = (ring_b,)
strategy = Strategy(summary="A strategy for a goal alone", because=(sells,))
loose_limit = Constraint(summary="A constraint needs only an object", because=(sells,))
bare_limit = Constraint(summary="A constraint with no object", because=())

# modules: covered by a part, by a whole, or not at all
shop = Part(summary="Covered by its part")
till = Part(summary="Delivers paying", parent=shop, satisfies=(pay, guided, paged, unguided, unguided_guess))
drawer = Part(summary="Covered by its whole", parent=till)
shelf = Part(summary="A sibling nothing covers", parent=shop)
quick = Part(summary="Delivers the qualities", satisfies=(speed, narrower, paying))
guess = Part(summary="Delivers only a guess", satisfies=(maybe,))
d_module = Decision(summary="Rests on a module, which gives no reason onward", because=(quick,), options=())
d_untargeted = Decision(
    summary="Rests on a quality with no target",
    because=(untargeted,),
    options=(),
    why="It was the nearest need to rest on.",
)
d_options = Decision(
    summary="A decision whose options carry no why",
    because=(pay_seen,),
    options=("A plain option", Rejected("An empty why", "")),
    why="It shows what an option with no why looks like.",
)
shop.because = (d_chain, d_limit, d_criterion, d_quality, d_feature, d_mixed, exit_a, d_goal, d_fact, d_none, d_over_guess, ring_a, strategy, loose_limit, bare_limit, d_module, d_untargeted, d_options)

# the other grounded classes
s_pay = Scenario(summary="Paying runs", involves=(shop,), serves=(pay_seen,))
s_none = Scenario(summary="A scenario that serves nothing", involves=(shop,))
s_goal = Scenario(summary="A scenario that serves a goal", involves=(shop,), serves=(sells,))
moment = Situation(summary="Someone comes to the product")
g_pay = Guide(summary="A guide someone needs", title="Needed", when=moment, serves=(pay,))
g_when = Guide(summary="A guide nobody knows when to read", title="Unread", when="Always.", serves=(pay,))
g_none = Guide(summary="A guide nobody needs", title="Unneeded", when=moment, why=("It seemed useful.",))
g_helper = Guide(summary="A guide the helper needs", title="Helping", when=moment, serves=(guided,))
entry = Page(summary="An entry the helper is given", title="Entry", path="entry.txt", when=moment, serves=(paged_seen,))
std = Standard(summary="A standard for a fact alone", rule="Keep it.", because=(fact,))
place = Placement(summary="A placement for a fact alone", path="nowhere", optional=True, because=(fact,))
kept = Kept(summary="A rule someone needs", because=(d_story,))
unkept = Kept(summary="A rule nobody needs")
rendered = Rendered(summary="A rendered file with no object to say when", path="out.txt", when="Always.")
