# Briefing and knowledge objects

Read before writing or changing a knowledge object or a project's briefing, and when a project's briefing fails, misleads you, or exceeds its budget. SKILL.md says when to run the briefing and what to do when a project has none; this document says what it is built from and how it lives. How objects are written, and the meta-code that reads them, is `guide objects`.

An agent's first reflex in a project is to search the code, and a route that takes several steps to follow loses to that reflex. So what every session needs arrives from one command and is read in full. It is printed from objects the language itself checks, so it cannot drift from them, and its size is measured on every run, so bloat of the knowledge or of the structure shows as one number.

## Every fact belongs to an object

A module, an actor at the system's boundary, a machine role (what it requires and runs, never what its host is doing: `references/environment.md`), a constraint, a practice many modules follow, a decision, a piece of evidence, a debt, a requirement: each is an object. Nothing architectural lives outside one, for the reasons under "What an object buys".

- **Objects are the project's own language.** They are Python or TypeScript objects in the project's `knowledge/` package, instances of classes this skill provides and the project extends. A reference is a variable, so a deleted premise is an import error and a rename is the editor's refactoring; a required attribute is a constructor parameter. The language does the checking that a text format would need a parser for.
- **A reason is a reference.** An object names its premises: a module the decisions it is shaped by, a decision the goals, constraints, evidence, and requirements it rests on and the options it weighed, a standard, rule or constraint the requirements or facts it serves; one of these that names none fails the check. Prose is an attribute, used only for what structure cannot say: the weighing itself, a narrative, an intent.
- **Requirements sit below architecture.** `knowledge/requirements/` holds functional and non-functional requirements; `knowledge/architecture/` references them and never the reverse. A quality requirement is a requirement that answers arc42 chapters 1 and 10; it has no second home in the architecture.
- **A class needs two instances; an object needs a reason.** Machines doing the same work are instances of one class, and an instance sets only what differs. Create a class only when at least two instances share its attributes or a rule applies to all of them: an abstraction with one instance is a layer to read and nothing to share. An object needs no second instance: that something else refers to it is reason enough (a goal, a constraint, one piece of evidence).
- **arc42 is a set of questions, not a set of files.** Each standard class answers a chapter and carries that chapter's question; `types` prints them, so read the question before writing the object, and write only what answers it. A chapter is complied with when its objects answer it. A chapter with nothing to say holds an ordinary object saying so, such as a node whose summary is "not deployed yet".

## What an object buys, and how to find the objects

Prose that no mechanism reads is the part of a knowledge system that drifts unnoticed: when it is wrong nothing fails, and every later decision bends. An object buys four things, and each is a reason to make something an object or an attribute instead of text.

| It buys | Because | Without it |
|---|---|---|
| **A check** | a required attribute is a constructor parameter, a closed vocabulary is a type, a dangling reference is an import error, and `check()` compares what describes code with the code | a wrong or missing statement fails nothing |
| **A query** | `area`, `list` and `dependents` return objects by what a reader chooses by | the reader assembles a picture from searches |
| **One source** | what several objects share is one object they reference, so a change is made once and its dependents are found | every copy drifts |
| **A node others can reference** | a module, decision, debt or scenario names it, so a premise that changes finds its dependents, a rule nobody follows is found, and a reference to what was deleted is an import error | the dependency is a mention in prose that nothing follows |

Commonality is the means, not the aim: several things become one class because the same check, query or rule applies to all of them. So when you turn a body of documents into objects, do not copy the shape the old documents or their tool had, and do not judge a document by its shape: bullets, headings and the count of code paths say what its author did, not what depends on it. Judge each claim. A document stays prose only when you can say which of its claims no object would ever name. Ask of every element:

1. **What refers to it, and what does it rest on?** Another object that needs to name it (a module that follows a rule, a decision resting on a premise, a debt concerning a module) makes it an object however few share its shape. A reference points from the dependent to what it rests on, never back and never in a cycle: a premise that lists its dependents is a second source, and `dependents` already answers it.
2. **What notices when it is wrong or missing?** If nothing, or only a search for a word, it is an attribute or type the constructor enforces, or a check over the code it describes.
3. **Would a reader choose among the objects by it?** Then it is an attribute the query lines show (`tag()`), not a sentence in the body.
4. **Does it repeat across objects with a meaning of its own?** A value that recurs and carries a rule or an explanation (a category with its repair rule, an occasion several debts wait for) is an object the others reference, not a string they copy.

Each arc42 chapter states the relation its objects answer, which is where question 1 starts:

| Chapter | What refers to what |
|---|---|
| 1 | a module satisfies the features, stories or qualities it is responsible for, and every feature is satisfied |
| 5 | a module is a part of another, depends on modules, and is depended on; each level's dependencies are the roll-up of the level below |
| 6 | an interaction involves modules |
| 8 | a module follows a practice, by naming it in `because` |
| 9 | a choice rests on premises, and a module is shaped by it |
| 10 | a scenario serves a goal or a quality, and is held by tests |
| 11 | a debt concerns modules |

What none of the four reaches is prose: the weighing, the mechanism, the intent. It stays in `text` or in a Document the object points to.

## Two layers

**The first layer is the briefing**, the output of the one command `AGENTS.md` names. It prints the project's goals and the session-wide standards in full, then the dimensions to look everything else up by, then its own size against the budget, then its health. It never lists objects, because objects multiply and every session would pay for all of them.

- **Types:** each with the question it answers and how many objects it has.
- **Areas:** each top-level module with its responsibility. An object belongs to the areas of the modules linked to it by any relation but a citation, one step only, and to the module owning the file it is written in, so a guide's objects sit in the guides' area; the module holding the knowledge package is nobody's home, because knowledge about the system is not part of it. Only a system-wide class may belong to no module, such as a standard, a strategy or a term; any other object that nothing but citations joins to a module, even through other objects, fails the check, and a requirement or fact is reached through `requirements` instead. An architecture module is the project's own division of the system, which need not follow any one language's packages; a list of areas too long to read is a structure to repair, not a list to group in prose.

**The second layer** is a query along a dimension, `area <module>` or `list <type>`, which prints one summary line per object; then the object itself, read in its source. Deeper material is followed by its references: a decision's evidence is reached from the decision.

Only goals and standards are printed in full, because nearly every session acts differently for knowing them. A rule that only some areas need is a concept reached through those areas, not a standard. Write a summary as a line a reader chooses by: what the module is responsible for, what the rule requires.

## Lifecycles

- **Decisions, evidence and concepts are collected.** One that nothing references is reported and deleted in the change that orphaned it; Git keeps it. A decision lives because a module or a later decision rests on it, and a concept because a module follows it, so when the module is restructured and stops naming it, it leaves without anyone judging it stale.
- **Debts reference what they concern** and carry the condition that makes them worth paying. A paid one is deleted. `list debt` is the overview; nothing keeps a second list.
- **A changed premise is judged by whoever changes it.** A deleted premise breaks every reference to it, and the import fails. A premise whose meaning changes breaks nothing: run `dependents` on it, read each object it prints, and correct or delete what no longer holds. No mechanism can judge a change of meaning; that is the accepted limit of the model.

## Staying connected to the code

An agent may read the briefing, search, and edit the code without touching an object, and nothing in a document notices; that is how architecture documents drift. So every object that describes code checks itself against it, in the gate and in every briefing. What the code states is derived, never written into an object, because what is not written cannot drift.

- **A class that describes code implements `check()`,** and the base class makes it abstract, so such a class cannot be instantiated until the project has said how it is checked. How is the project's choice, because an architecture module is not a language's module: a Python package can be checked by its directory and its imports, a TypeScript application by its entry and its compiler, a native library by its build target.
- **A rule over the whole project is an object too:** every package has a module, no import crosses a boundary, every document is registered. Its `check()` scans what it governs.
- **The briefing prints the result as one health line**: clean, or which checks fail and how many, never the details (`check` prints those). A check that raises or exceeds its time is a failure in that line, never a failure of the briefing.
- **A known gap is a warning, never silence.** Prose that is still to become objects is registered by a `Document` that says which arc42 chapters it holds; every briefing prints one warning for it, and `clean` appears only when there is none. The chapter then needs no object yet, so a migration can proceed one area at a time, and the warning shrinks as the files are deleted. A declared gap that is silent is how a reader takes an unfinished knowledge system for a complete one; one that fails the gate would only teach the project to hide it. The declaration lives beside the prose it describes, not in a list someone must remember to shorten.
- **An anomaly already there when a session starts is a loss of control:** report it and let the user weigh it (`references/refactoring.md`, "Regaining control"); do not repair it unasked. One your change introduced is part of your change, and the gate stops the commit until it is fixed. When an anomaly you did not cause blocks your commit, stop and put it to the user.
- **What no check can see is whether a summary still says what the code does.** The agent who changes the code finds the module's object through the area it touched; no mechanism makes it read it.

## The tool

The base classes and the runner are meta-code from this skill, copied into `knowledge/` in the project's language and never edited there; the project's budget and timeouts are a `Project` object of its own. A project that needs the meta-code changed gets the change made in this skill, with a fixture, and then copied by update (`guide objects`, "Changing the meta-code"). `check` runs in the lightweight gate (`references/verification.md`).

## Building one

Building a briefing is a migration, done only on the user's instruction (SKILL.md, "A project with no briefing").

1. **Survey, read-only:** languages, the system's parts and their boundaries, entry points, dependency direction, the documents and what each holds.
2. **Propose to the user before writing anything:** the architecture modules and how each kind is checked, the project rules, the budget, the class changes the project needs, and the first area to migrate. These decide what every later session reads, so they are the user's to confirm.
3. **Start minimal:** copy the meta-code, write the goals, the constraints, the modules with their checks, the rules, and the session-wide standards, and reduce `AGENTS.md` to the one command. While areas remain unmigrated, their old documents are registered with `unmigrated` and one standard says how to find them; each warning goes with its files and the standard with the last.
4. **Migrate one area at a time.** Before generating objects from a body of similar documents, show the user the shape the four questions found: the objects, their attributes and types, and the references between them with their direction (who names whom): it decides what every later session reads. Then turn the area's documents into objects, cutting what restates the code (`references/coding.md`, step 5), and retire the old navigation for that area. Each area is usable on its own, and the next is chosen on the user's instruction (`references/refactoring.md`, "Regaining control").

Whether it works shows in the locating cost each later report states (`guide reporting`).

## When it breaks

| Breakage | What to do |
|---|---|
| It fails to run | Every session needs it first, so repairing it is the first step of your task. A fault in the meta-code is fixed in this skill and copied by update; when that is not cheap, stop and put it to the user. |
| It is false: it says what the code does not | Correct the object, inside your change, and report it as a false claim. |
| It is missing something: you found what you needed by searching | Write the missing object or summary inside your change. |
| It exceeds its budget | The knowledge or the structure is losing control: stop and put it to the user (`references/refactoring.md`, "Regaining control"). Raising the budget is the user's trade-off. |
| You can read it but cannot choose from it | The model or a class is wrong for this project. Put the change to the user; a change to the meta-code is made in this skill, for an observed problem, because every addition is paid by every session. |
