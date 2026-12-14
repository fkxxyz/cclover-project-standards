"""Who uses the skill, what holds of them, and the situations they come to it in."""

from .._meta import Circumstance, Situation, User

director = User(summary="The person who owns the projects and directs agents to work in them.")
agent = User(summary="An agent that loads the skill in a session and works in one of the director's projects.")
reader = User(summary="A person or an agent who meets the repository on GitHub without having loaded the skill.")

by_outcome = Circumstance(
    summary="The director follows only the direction of the work and reads neither the code nor the documents.", of=director
)
scarce_attention = Circumstance(
    summary="The director's attention and typing are the scarcest resources of a session.", of=director
)
parallel_sessions = Circumstance(
    summary="The director runs many sessions on many worktrees of one machine at once, each changing its own small feature.",
    of=director,
)
fallible = Circumstance(summary="The director is a person, not an oracle, and can be wrong about what is better.", of=director)
agents_operate = Circumstance(
    summary="Agents do all maintenance of the director's projects, operations included, and no person maintains them by hand.",
    of=director,
)

no_memory = Circumstance(
    summary="An agent starts every session with no memory, so its only map of a project is what earlier sessions left in it.",
    of=agent,
)
instruction_only = Circumstance(
    summary="An agent serves only the instruction it was given and holds no values of its own about the project's long-term state.",
    of=agent,
)
search_reflex = Circumstance(
    summary="An agent's first reflex is to search the code, and it skips a route that takes several steps to follow.", of=agent
)
no_time_sense = Circumstance(
    summary="An agent does not feel how long a tool call takes, because the waiting is borne by the director.", of=agent
)
code_not_prose = Circumstance(
    summary="An agent writes and maintains code well and documents poorly, padding prose with special cases and detail.", of=agent
)
obeys_rules = Circumstance(
    summary="An agent obeys a written rule as authority and will not take a cheaper way that the rule's unstated reason would allow.",
    of=agent,
)
stuffs_arc42 = Circumstance(
    summary="An agent knows arc42 yet puts everything into it unless reminded of what each chapter is for.", of=agent
)

session_start = Situation(summary="An agent begins a session in a project.")
migration = Situation(summary="The director orders a project's knowledge built or migrated.")
knowledge_change = Situation(summary="An agent writes or changes knowledge: an object, a guide, or a rendered file.")
code_change = Situation(summary="An agent is about to design or change code.")
checking = Situation(summary="An agent is about to verify a change.")
learned = Situation(
    summary="A session learns what no document states: a failed attempt, a convention in practice, a purpose, or a trade-off."
)
machine_fact = Situation(summary="A task needs a fact about the machine or the deployment.")
out_of_control = Situation(
    summary="An agent finds a project, or the area of its task, out of control, or the director orders a repair."
)
defect = Situation(summary="Behaviour differs from what is expected: a bug report, a failing test, or any error.")
reporting = Situation(summary="An agent is about to report to the director.")
committing = Situation(summary="An agent is about to commit or push.")
