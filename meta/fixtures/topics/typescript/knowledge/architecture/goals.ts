import { Constraint, Goal, Strategy, Term } from "../_meta/index.ts";
import * as requirements from "../requirements.ts";
import { Customer } from "../types.ts";
import * as a from "../limits/a.ts";
import * as b from "../limits/b.ts";
import * as c from "../limits/c.ts";
import * as d from "../limits/d.ts";
import * as e from "../limits/e.ts";
import * as f from "../limits/f.ts";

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
  because: [sell, one_currency, () => requirements.fast, a.rule_00, a.rule_01, a.rule_02, a.rule_03, a.rule_04, b.rule_05, b.rule_06, b.rule_07, b.rule_08, b.rule_09, c.rule_10, c.rule_11, c.rule_12, c.rule_13, c.rule_14, d.rule_15, d.rule_16, d.rule_17, d.rule_18, d.rule_19, e.rule_20, e.rule_21, e.rule_22, e.rule_23, e.rule_24, f.rule_25, f.rule_26, f.rule_27, f.rule_28, f.rule_29],
  why: "One deployable serves every page from memory, so each page answers within its 300 ms target.",
});
export const terms = new Term({ summary: "Cart: the goods a shopper has chosen and not yet paid for" });
