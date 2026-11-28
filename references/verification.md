# Verification

Read before running any check, before adding or removing a test, and when the user instructs you to tidy the tests.

## Why

A test run costs the machine and the user's time, not yours: to you it is one tool call. With many sessions and worktrees each changing a small feature, a habit of running everything multiplies into wasted CPU and hours. So cost is made visible as a number, and the amount of verification is bounded by rule.

## Never run the full suite

You do not run the full test suite on your own initiative, at any point: not after a change, not before a commit, not to confirm health. It runs in CI, or when the user orders it. This holds in every worktree and session. Exception: a task whose subject is the test suite itself, or an explicit user order.

## Layers

| Layer | Run | When | Budget |
|---|---|---|---|
| **Gate** | one fixed command: type check plus fast, deterministic proofs | after every change | below |
| **Necessary proof** | only the tests guarding the behavior your change touched, by file path | when the change touches that behavior | each test within the same budget; a slow test only when its guarded behavior is touched, one file |
| **Full suite** | CI or user order | never by you | none |

Gate budget, in seconds of wall time:

| Time | Rating | Action |
|---|---|---|
| under 1 | excellent | none |
| 1 to 2 | good | none |
| 2 to 5 | poor | report it |
| over 5 | bad | report it with a repair suggestion |
| over 10 | must fix | a test that pushes the gate past 10 seconds is made faster or moved out of the gate; not left in |

Keep checks light on the machine: other sessions share it. Prefer a single process; never raise parallelism to finish faster.

## Make time visible

Wrap every check in `time` and read the number. Put it in the report: "gate 3.1 s, 2 targeted tests 0.8 s". Do not report a check without its time.

The project's baseline lives in its global status document (class Status): the gate command, its time, the date measured, and the necessary-proof map. With no baseline, measure the gate on first use and record it. A gate time over budget that your change did not cause is reported, not repaired: the repair is a tidy-tests instruction from the user.

The necessary-proof map (area to the tests guarding it) is listed in `AGENTS.md` or its structure map, so you read it instead of guessing. When your change touches a behavior with no listed proof, choose the cheapest sufficient test and add the line to the map.

## Admitting a test

1. Search the existing tests for a proof of the same behavior. If one exists and is sufficient, add nothing.
2. Give the invariant one cheapest sufficient primary proof, at the lowest level that fully establishes it. Add a second proof only for a different boundary, environment, or failure mode.
3. The test must fail without your change, be deterministic, and use no fixed waits or real network, clock, or large I/O unless that is the contract under test.
4. A test too slow for the gate goes outside it, with its place in the necessary-proof map.
5. If your change makes an older test redundant, retire it in the same change.

The net check applies: test count and gate time grow only when capability grows. A regression test per bug is not automatic; add it only when no existing proof covers the risk.

## Tidy tests

Run when the user instructs it, or when a report suggested it. The instruction authorizes it; commit apart from feature work.

1. **Measure.** Time each test or file, on the machine's normal load. Rank by time; list the gate's total and slowest contributors.
2. **Find the unstable.** A test that passes alone and fails in a full run, or depends on order, load, or timing, is defective. Retry and skip are not repairs; fix the cause or retire it.
3. **Map overlap.** For each important invariant, list every proof across unit, contract, integration, end-to-end, parity, migration, and manual layers.
4. **Decide per proof:** retain (cheapest sufficient proof, or a genuinely different boundary), migrate (move to a faster level that fully establishes it), or retire (another proof covers the risk). Keep an integration test when no lower level establishes the real contract. A fast but insufficient proof is not an improvement.
5. **Rebuild the gate** to what is fast and deterministic; move the rest outside it, mapped to the areas they guard.
6. **Look for shared causes:** giant shared fixtures, fakes copying production logic, mixed-purpose files, names no longer matching behavior, expensive workspace setup, fixed delays, a single worker or serial order without a recorded reason.
7. **Report** the gate time and test count before and after, and what was retired, by reason.
