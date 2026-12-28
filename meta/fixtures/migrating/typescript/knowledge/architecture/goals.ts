import { Constraint, Goal, Strategy } from "../_meta/index.ts";
import * as requirements from "../requirements.ts";

export const sell = new Goal({
  summary: "Sell goods to shoppers",
  text: "Revenue comes from completed checkouts.",
});
export const one_currency = new Constraint({
  summary: "Prices are in one currency",
  because: [() => requirements.ordered],
  why: "A cart that priced two currencies could show no one total the shopper can pay.",
});
export const monolith = new Strategy({
  summary: "One deployable web application",
  because: [
    sell,
    one_currency,
    () => requirements.searches_miss,
    () => requirements.one_minute,
    () => requirements.ordered,
  ],
  why: "One deployable serves every page from the same catalogue, so no page waits on another service.",
});
