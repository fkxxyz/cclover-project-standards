import { Constraint, Goal, Standard, Strategy } from "../_meta.ts";
import * as requirements from "../requirements.ts";

export const sell = new Goal({
  summary: "Sell goods to shoppers",
  text: "Revenue comes from completed checkouts.",
});
export const one_currency = new Constraint({ summary: "Prices are in one currency", because: [sell] });
export const monolith = new Strategy({
  summary: "One deployable web application",
  because: [sell, one_currency, () => requirements.searches_miss, () => requirements.one_minute],
});
export const commit_rule = new Standard({
  summary: "Commits",
  rule: "A commit message is one line in English.",
  because: [() => requirements.one_line],
});
