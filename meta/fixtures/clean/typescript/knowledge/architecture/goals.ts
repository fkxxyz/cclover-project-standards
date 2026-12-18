import { Constraint, Goal, Standard, Strategy, Term } from "../_meta.ts";
import * as requirements from "../requirements.ts";
import { Customer } from "../types.ts";

export const sell = new Goal({
  summary: "Sell goods to shoppers",
  text: "Revenue comes from completed checkouts.",
  solves: [() => requirements.abandoned],
  metrics: ["Nine in ten carts that reach payment are paid"],
});
export const one_currency = new Constraint({ summary: "Prices are in one currency", because: [sell] });
export const shopper = new Customer({ summary: "A person who buys" });
export const monolith = new Strategy({
  summary: "One deployable web application",
  because: [sell, one_currency],
});
export const terms = new Term({ summary: "Cart: the goods a shopper has chosen and not yet paid for" });
export const commit_rule = new Standard({
  summary: "Commits",
  rule: "A commit message is one line in English.",
  because: [() => requirements.one_line],
});
