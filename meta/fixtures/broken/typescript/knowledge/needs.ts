import { Agent, Criterion, Feature, Story, User } from "./_meta/index.ts";
import { whole } from "./faults.ts";

export const who = new User({ summary: "Someone" });
export const other = new User({ summary: "Someone else" });
export const wrong_agent = new Agent({ summary: "Acts for another user", acts_for: other });
export const empty_agent = new Agent({ summary: "Acts for nobody", acts_for: [] });
export const adrift = new Feature({ summary: "Serves no goal" });
export const placed = new Feature({ summary: "Names a module", parent: adrift, qualities: [whole] });
export const bare = new Story({
  summary: "Has no criterion",
  of: placed,
  user: who,
  want: "Something",
  so_that: "A reason",
});
export const mismatch = new Story({
  summary: "Mismatched caller",
  of: placed,
  user: who,
  agent: wrong_agent,
  want: "Something",
  so_that: "A reason",
});
export const nobody = new Story({
  summary: "Has no caller",
  of: placed,
  want: "Something",
  so_that: "A reason",
});
export const loose = new Criterion({
  summary: "Belongs to no story and is not provisional",
  tests: ["tests/none.py::missing", "no-separator"],
});
