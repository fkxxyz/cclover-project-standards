import { GovernanceKind, Placement, Standard } from "../_meta/index.ts";
import * as requirements from "../requirements.ts";
import { sell } from "../architecture/goals.ts";

export const commit_rule = new Standard({
  summary: "Commits",
  rule: "A commit message is one line in English.",
  because: [() => requirements.one_line, () => requirements.checkout],
  kind: GovernanceKind.WORKFLOW,
});
export const knowledge_rule = new Standard({
  summary: "Knowledge objects",
  rule: "Update knowledge objects before editing code.",
  because: [() => requirements.unnamed_unread, () => requirements.checkout],
  kind: GovernanceKind.KNOWLEDGE,
});
export const src_layout = new Placement({
  summary: "Application source modules",
  path: "src",
  rule: "Place each module under its area folder in src/.",
  because: [sell, () => requirements.checkout],
});
