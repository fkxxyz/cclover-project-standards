# Verification

Read before running any check, before adding or removing a test, and when the user instructs you to tidy the tests.

## Why

The cost of verification is repetition, not any one run: the same content checked again "to be sure", a whole run repeated after one fix, a failure that is not yours chased for an hour, a check needed once kept as a permanent test. A run costs the machine and the user's time, not yours: to you it is one tool call, and the habit multiplies across sessions and worktrees. So this document fixes what each kind of check may cost, what a change owes, and when to stop.

## When to stop

1. Before running anything, name the layer and the smallest check that proves the deliverable. When it passes, stop: no second check "to be sure".
2. A verdict on given content is final. The same content is not checked again, in any worktree. Content is everything the check reads; one that reads an input outside the versioned tree (an ignored list, an environment file) names it, or its verdict is not final.
3. No run means everything. Never run the full suite, and never reach it by naming every check one by one: not after a change, not before a commit, not to confirm health. Exception: a task whose subject is the test suite itself, or an explicit user order.
4. A project's required checks run at a commit, not after every edit; between edits the smallest check that proves the work is enough.
5. A failure is yours to handle only if your change caused it. After a fix, rerun only the checks that failed, never the whole run, and never with a flag that forces a rerun of what already passed. Any other failure (another session's uncommitted work, a check already broken on the mainline, a missing capability such as a native library) is reported with the evidence that it is not yours, and is neither fixed nor worked around by repairing the environment. It does not block the commit: say in the commit message or report which checks did not pass or run, and why. The maintainer accepts the risk of a missed failure in exchange for the time an over-cautious rerun costs.

## Layers

The layer decides the cost, and the cost decides the layer: a check is placed by what it costs, not by its subject.

| Layer | Runs | Who starts it | Limit |
|---|---|---|---|
| **Lightweight gate** | at every commit: formatting, lint, types, document checks, fast deterministic proofs | the commit hook, automatically | the whole set totals at most 5 s |
| **Test group** | when the change reaches what the group proves | the project's selection of what the change owes, never your sense of relevance | one test 5 s of CPU on one core; the group 20 s, startup included |
| **Explicit test** | only when the user names it | the user | one test 30 s of CPU |
| **Throwaway test** | once, to prove a refactor or a migration equivalent | you | none, and it is never committed |

- **The limit belongs to the layer, and no declaration raises it.** A test over it is shrunk to the smallest input that still kills the bug it is about, split into a group of its own, or moved to the explicit layer. A proof is never deleted to meet a limit.
- **An explicit test needs the user's authorisation.** It exists for a proof worth keeping that cannot be made small. Do not start one because it looks relevant: it occupies cores the user and other sessions are working on. Say which you would run and why, and wait.
- **A throwaway test never enters the repository.** It lives in a temporary directory outside the project and is deleted when it has answered. What survives is its conclusion: one sentence in the report, or a record in the project's evidence place when a later reader would act differently for knowing it. A proof the project needs for good is not throwaway: it goes through "Admitting a test".
- **What a change owes is decided by what each check reads against what the change touched.** A project with a selector uses it. One without lists "area → the proof that guards it" in `AGENTS.md` or its structure map, so you read the map instead of guessing; when your change touches an area with no listed proof, choose the cheapest sufficient test and add the line to the map.
- Keep checks light on the machine, which other sessions share: one process, and never raise parallelism to finish faster.

## Make time visible

Wrap every check in `time` and read the number; put it in the report: "lightweight gate 2.1 s, 2 targeted tests 0.8 s". Do not report a check without its time. A check over its layer's limit that your change did not cause is reported, not repaired: the repair is a tidy-tests instruction from the user.

## Admitting a test

1. Search the existing tests for a proof of the same behavior. If one exists and is sufficient, add nothing.
2. Give the invariant one cheapest sufficient primary proof, at the lowest level that fully establishes it. Add a second proof only for a different boundary, environment, or failure mode.
3. The test must fail without your change, be deterministic, and use no fixed waits or real network, clock, or large I/O unless that is the contract under test.
4. A test over the test-group limit does not go in as it is: shrink it, or move it to the explicit layer with its place in the map.
5. A check needed once (the old and the new give the same output, a migrated store reads back) is a throwaway test, not an admitted one.
6. If your change makes an older test redundant, retire it in the same change.

The net check applies: test count and run time grow only when capability grows. A regression test per bug is not automatic; add it only when no existing proof covers the risk.

## Tidy tests

Run when the user instructs it, or when a report suggested it. The instruction authorizes it; commit apart from feature work.

1. **Measure.** Time each test or file, on the machine's normal load. Rank by time; list each layer's total and its slowest contributors.
2. **Find the unstable.** A test that passes alone and fails in a full run, or depends on order, load, or timing, is defective. Retry and skip are not repairs; fix the cause or retire it.
3. **Map overlap.** For each important invariant, list every proof across unit, contract, integration, end-to-end, parity, migration, and manual checks.
4. **Decide per proof:** retain (cheapest sufficient proof, or a genuinely different boundary), migrate (move to a faster level that fully establishes it), or retire (another proof covers the risk). Keep an integration test when no lower level establishes the real contract. A fast but insufficient proof is not an improvement.
5. **Rebuild the layers** to their limits: what is fast and deterministic stays in the lightweight gate and the test groups; the rest moves to the explicit layer, mapped to the areas it guards; a one-time proof leaves the repository.
6. **Look for shared causes:** giant shared fixtures, fakes copying production logic, mixed-purpose files, names no longer matching behavior, expensive workspace setup, fixed delays, a single worker or serial order without a recorded reason.
7. **Report** each layer's time and test count before and after, and what was retired, by reason.
