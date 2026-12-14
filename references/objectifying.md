# Turning documents into objects

Read before turning a document into knowledge objects, and before migrating the next one. Prose maintained by agents grows without bound, and an object's fields with the one-sentence limit are what keep it bounded. A conversion done by one method gives every document the same shape, whoever converts it.

## Decide what is worth an object

- **Only long-term knowledge becomes objects.** An object is kept and checked for as long as the project lives, so what will not be read again only costs.

| When | Do |
| --- | --- |
| An incident analysis, a history section, or a note added later about what changed | Move the conclusion that still holds into the object it concerns, then delete the text; Git keeps it |
| A document only people read: the README, and what it links because it cannot hold it | Keep it as prose |
| Anything else tracked in the repository | Turn it into objects, and render any file an agent or a framework must read |

## Find the schema the documents already have

1. **Count the section headings across the documents of one family.** Headings that recur across many documents are the fields of a class the writers already followed without a mechanism.
2. **Use a standard class first, and the project's existing classes next.** Create a subclass only when at least two instances share its fields or a rule applies to all of them. (`references/briefing.md`, "Every fact belongs to an object")
3. **Read one document of the family to its end before converting it.** Its recurring sections map to fields; a section that fits no field is either another object or text to delete.

## Turn each sentence into an element

Classify every sentence by what it says, and write it as what that kind becomes.

| When | Do |
| --- | --- |
| A claim and the reason a reader can check it by | A `Point` |
| An action whose order matters | A `Step` |
| What to do in one situation | A `Case` |
| A question the reader answers about their own work | A `Question` |
| An option that was weighed and not taken | A `Rejected` |
| A measured value | A `Measure`, with its unit and method |
| Context a reader needs before the rest | A plain sentence |
| A known gap, a limitation, or work left for later | A debt object |
| The meaning of a word | A term object |
| A pointer to another fact | A reference to the object that holds it |
| What the code, a schema, or a command already states | Nothing: delete it |

- **A sentence that does not fit 240 characters holds two claims.** Split it into two items, and never shorten it by dropping its reason.
- **A field holding a tuple of sentences is a list, not a paragraph in pieces.** Each item must stand alone, so a reader or a check can take one without the others.

## Write the references

- **A link, or prose that says see another place, becomes a reference to the object there.** A deleted target then fails the import or the check, where a link only goes dead.
- **A reference to an object defined later is `lambda: module.name`.** Two guides that cite each other would otherwise be a circular import. (`meta/README.md`)
- **A place in a hand-written file is an anchor.** Its check fails when the heading or the bold opening it names is renamed.
- **A document not yet converted is cited by an anchor into it.** When it is converted, each anchor into it is replaced by a reference to its section.

## Delete what an object does not need

- **Delete what restates the code.** It drifts from the code and buries what only knowledge can say.
- **Delete an introduction that lists what the document covers.** The rendered headings already say it.
- **Merge a fact split between an object and a file into the object.** An option named in an object and rejected in a file is one fact in two homes, and the file's half is the one that drifts.

## Render, and account for every claim

1. **Render the file and run the check.** The check must be clean before anything is compared.
2. **Compare the old file with the rendered one, claim by claim.** Each old claim is kept, merged into another object, or dropped with a reason.
3. **List for the user every claim you dropped or reworded.** What a conversion loses is a judgment, and the user weighs it on the rendered result.

- **How much a document shrinks depends on how bloated it was.** The limit first changes the structure, so a dense document that barely shrinks is not a failed conversion.

| Measured | Value | How |
| --- | --- | --- |
| Size of `references/reporting.md`, converted | 8.8 to 8.1 KB | Bytes before and after, a document that was already dense |

## Finish one document before the next

1. **Convert one document per change.** Each change can be stopped after, and a reviewer sees one conversion at a time.
2. **Delete the document object that registered the file.**
3. **Replace every anchor into the file with a reference to the section that now holds it.**
4. **Run the check until it is clean, then commit.**
