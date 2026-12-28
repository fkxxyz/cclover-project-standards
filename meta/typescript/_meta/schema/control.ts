/** What the skill requires of every project so that it stays under control, carried with the meta-code: a rule rests on the
 * one it protects, instead of each project restating it or asking its user for it. */

import { urlMod } from "../core/node.ts";
import { safeRealpath } from "../core/files.ts";
import { Quality, QualityKind } from "./requirements.ts";

const HERE = safeRealpath(urlMod.fileURLToPath(import.meta.url));

export const under_control = new Quality({
  summary: "The project stays under control across sessions, in its code and in its knowledge.",
  kind: QualityKind.MAINT,
  target: "A small task needs little exploration before the agent knows where to edit, and no tidying waits for the user to order it.",
}).carriedBy(HERE);

function part(summary: string, target: string): Quality {
  return new Quality({ summary, kind: QualityKind.MAINT, target, refines: under_control }).carriedBy(HERE);
}

export const bounded = part(
  "Files and directories stay small, because what only grows costs every reader until no one changes it safely.",
  "Size limits warn and then fail, except where a recorded reason says the size is right.",
);
export const nothing_unused = part(
  "Nothing stays that nothing uses, because dead code is still read, searched and maintained.",
  "Every code file is reached from something declared.",
);
export const designed_first = part(
  "A change is designed before it is written and leaves the project no more complex unless what it adds is worth it.",
  "Each report says what the change added and why that is worth its cost.",
);
export const usable_through = part(
  "A change to what someone uses works from start to finish, so its user does not have to point out each missing piece.",
  "Each story the change touches is walked through the real interface, or reported unverified.",
);
export const fixed_at_cause = part(
  "A defect is fixed in the structure that allowed it, so the same fault does not return in another place.",
  "Each defect report names the cause and why the structure can no longer produce it.",
);
export const repaired_in_slices = part(
  "A repair goes one slice at a time and leaves none half migrated, so the work can stop after any slice.",
  "Each slice ends with the old code deleted and the knowledge current.",
);
export const checked_cheaply = part(
  "A change is verified by the smallest check that proves it, so parallel sessions do not wait on each other's checks.",
  "A session runs the fast gate and only the checks its change owes.",
);
export const proofs_anchored = part(
  "Every test proves a stated claim, so it leaves with the claim and the suite does not only grow.",
  "A test file that no claim names fails the check.",
);
export const recoverable = part(
  "An operation that cannot be undone is backed up and checked against an invariant before its result is published.",
  "Its record names the backup and the comparison before and after.",
);
export const others_work_kept = part(
  "Sessions working at once neither overwrite nor ship each other's unfinished work.",
  "A commit holds only the changes its own session made.",
);
export const choices_surfaced = part(
  "A trade-off of effort, priority or risk reaches the user instead of being taken unseen.",
  "Each report names the choices made for the user.",
);
export const losses_seen = part(
  "The user sees the project losing control while it happens, not after.",
  "Each report names the debt and knowledge problems the change added or found.",
);
export const found_directly = part(
  "A session finds what binds a change from the briefing and a query, without exploring.",
  "Every top-level path belongs to a module, and every node the briefing reaches stays within the node limit.",
);
export const agents_guided = part(
  "What is built for an agent is reached through a guide, because an agent remembers nothing from earlier sessions.",
  "An agent's story that no guide or page serves fails the check.",
);
export const knowledge_true = part(
  "The project's knowledge states what is true now, because what is stale is still believed.",
  "What a check can compare with the code is checked, and no document goes unnamed.",
);
export const knowledge_lean = part(
  "Knowledge holds each fact once and only what a reader cannot derive, because what bloats the context buries what matters.",
  "Every node stays within the node limit, and what nothing rests on leaves.",
);
export const reasons_given = part(
  "Every rule and choice carries its reason, so it can be questioned and retired when the reason ends.",
  "A rule or choice that gives no reason fails the check.",
);
export const learning_kept = part(
  "What a session learns that still holds a month later is written where the next session finds it.",
  "The user no longer orders knowledge to be written down.",
);
export const machine_apart = part(
  "The repository holds nothing of one machine or deployment, and a session still finds those facts without asking.",
  "No tracked file names a host, address or local path, and a standard routes to the ignored file that does.",
);
export const need_traced = part(
  "Everything built traces to someone who needs it, so nothing is kept for nobody.",
  "A choice whose reasons reach no confirmed requirement fails the check.",
);
export const boundary_stated = part(
  "Who uses the product from outside, and through what, is stated, so a change at that boundary knows whom it affects.",
  "Every user and agent is represented by a party at the system boundary.",
);
export const goals_approached = part(
  "The design says how each goal is met, so no goal is left to chance and no approach outlives its purpose.",
  "Every goal is served by a strategy, and every strategy serves a goal.",
);
