# Irreversible operations

Read before rewriting history, force-pushing, deleting or migrating data, or changing a production system.

## Why

Such an operation has one undo: the backup made first. A mistake found afterwards costs what it destroyed, and the user
pays. So most of the work is before the operation: knowing what must stay true and being able to show that it did.

## Outcome

The operation changes exactly what it was meant to, and you can show both halves: what is gone, and that what must stay
is identical.

## Boundaries

- Name the invariant and a cheap comparison before and after (a tree hash for a history rewrite, row counts and a
  checksum for a migration, the rendered configuration for a deploy). Without one, "it worked" is a belief.
- Verify the backup before the operation, and record where it is: it is the only undo.
- Set other writers' work aside, neither sweeping it along nor discarding it: uncommitted work of other sessions is not
  yours.
- Publish last, after the result is checked from a fresh copy. Before a force, confirm the remote holds nothing your copy
  lacks.
- A go-ahead covers the operation it names, not a neighbouring one.
- **A conversion script is a tool, not a method.** It runs once: outside the tree, deleted after, with the record keeping
  the inputs, the invariant and the numbers; one that runs again is guidance.
- Say what stays out of reach: what the remote keeps, deployed artefacts that carry old identifiers.

A strong default order, replaceable by a safer path: freeze, invariant, backup, run, compare and scan, publish, report.
Tool quirks belong in the project's own runbook, because they change with the tool.
