import { Constraint, Goal, Strategy, Term } from "../_meta/index.ts";
import * as requirements from "../requirements.ts";
import { Customer } from "../types.ts";

export const sell = new Goal({
  summary: "Sell goods to shoppers",
  text: "Revenue comes from completed checkouts.",
  solves: [() => requirements.abandoned],
  metrics: ["Nine in ten carts that reach payment are paid"],
});
export const one_currency = new Constraint({
  summary: "Prices are in one currency",
  because: [() => requirements.one_total],
  why: "A cart that priced two currencies could show no one total the shopper can pay.",
});
export const shopper = new Customer({ summary: "A person who buys" });
export const monolith = new Strategy({
  summary: "One deployable web application",
  because: [sell, one_currency, () => requirements.fast],
  why: "One deployable serves every page from memory, so each page answers within its 300 ms target.",
});
export const terms = new Term({ summary: "Cart: the goods a shopper has chosen and not yet paid for" });
