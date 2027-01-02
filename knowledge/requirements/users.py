"""Who uses the skill, what holds of them, and the situations they come to it in."""

from .._meta import Agent, Circumstance, Situation, User

user = User(
    summary="A person who directs agents in their software projects with this skill."
)
agent = Agent(
    summary="An agent that loads the skill in a session and works in one of the user's projects.",
    acts_for=user,
)

by_outcome = Circumstance(
    summary="The user follows only the direction of the work and reads neither the code nor the documents.",
    user=user,
)
scarce_attention = Circumstance(
    summary="The user's attention and typing are the scarcest resources of a session.",
    user=user,
)
parallel_sessions = Circumstance(
    summary="The user runs many sessions on many worktrees of one machine at once, each changing its own small feature.",
    user=user,
)
fallible = Circumstance(
    summary="The user is a person, not an oracle, and can be wrong about what is better.",
    user=user,
)
agents_operate = Circumstance(
    summary="Agents do all maintenance of the user's projects, operations included, and no person maintains them by hand.",
    user=user,
)

no_memory = Circumstance(
    summary="An agent starts every session with no memory, so its only map of a project is what earlier sessions left in it.",
    agent=agent,
)
instruction_only = Circumstance(
    summary="An agent serves only the instruction it was given and holds no values of its own about the project's long-term state.",
    agent=agent,
)
search_reflex = Circumstance(
    summary="An agent's first reflex is to search the code, and it skips a route that takes several steps to follow.",
    agent=agent,
)
no_time_sense = Circumstance(
    summary="An agent does not feel how long a tool call takes, because the waiting is borne by the user.",
    agent=agent,
)
over_checks = Circumstance(
    summary="An agent leans toward running more checks than its change needs, because a run looks diligent and shifts blame, while the waiting and the machine it takes are not its own.",
    agent=agent,
)
blocking_costs_more_than_bugs = Circumstance(
    summary="A bug that slips through is small to the user, found and fixed whenever it shows, while a blocked machine or session costs power, time and patience at once.",
    user=user,
)
salience = Circumstance(
    summary="Whatever has just entered an agent's context looks important to it, so it cannot tell what will last from what will not.",
    agent=agent,
)
code_not_prose = Circumstance(
    summary="An agent writes and maintains code well and documents poorly, padding prose with special cases and detail.",
    agent=agent,
)
obeys_rules = Circumstance(
    summary="An agent obeys a written rule as authority and will not take a cheaper way that the rule's unstated reason would allow.",
    agent=agent,
)
stuffs_arc42 = Circumstance(
    summary="An agent knows arc42 yet puts everything into it unless reminded of what each chapter is for.",
    agent=agent,
)

on_github = Situation(
    summary="A user meets the skill's repository on GitHub before installing it."
)
session_start = Situation(summary="An agent begins a session in a project.")
shaping = Situation(
    summary="The user says what a product should be or corrects the agent's picture of it, or the agent is about to record a requirement."
)
migration = Situation(
    summary="The user orders a project's knowledge built or migrated."
)
knowledge_change = Situation(
    summary="An agent writes or changes knowledge objects or documents."
)
knowledge_schema = Situation(
    summary="An agent sets up a knowledge package, defines a custom class, rule, or relation, or writes a guide or rendered page."
)
code_change = Situation(
    summary="An agent is about to design or change anything, or to suggest how, even when only investigating."
)
checking = Situation(
    summary="An agent is about to run a check, add or remove a test, or tidy the tests."
)
learned = Situation(
    summary="The user gives a reason, an attempt fails, or a fact no document states turns up."
)
machine_fact = Situation(
    summary="A task needs or states a fact about the machine or the deployment: a host, path, address, domain, or what is installed, stored or running there."
)
out_of_control = Situation(
    summary="A small change needs much reading, a briefing is wrong, a rule has no reason, or the user orders a repair, refactor or problem hunt."
)
defect = Situation(
    summary="Something is wrong, or the user says or asks whether it is: an error, a failing test, a rule not kept, a result, document or answer they object to."
)
reporting = Situation(
    summary="An agent is about to reply with a work or investigation result."
)
node_over_limit = Situation(
    summary="Something an agent reads is over its length limit, or stays under it only by being folded, numbered or cut in parts."
)
committing = Situation(summary="An agent is about to commit, merge or push.")
irreversible = Situation(
    summary="An agent is about to run an operation that cannot be undone: rewriting history, force-pushing, deleting or migrating data, or changing a production system."
)
