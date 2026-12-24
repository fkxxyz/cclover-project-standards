import { Criterion, Feature, Goal, Situation, Story, User } from "./_meta/index.ts";

export const steady = new Goal({ summary: "The shop keeps selling" });
export const keeper = new User({ summary: "A shopkeeper" });
export const selling = new Feature({ summary: "Selling stock", serves: [steady] });
export const sell = new Story({ summary: "Sell an item", of: selling, user: keeper, want: "Sell", so_that: "Money comes in" });
export const sold = new Criterion({
  summary: "A sale is recorded",
  of: sell,
  tests: ["tests/test_shop.py::test_price", "checks/smoke.py::smoke"],
});
export const busy = new Situation({ summary: "An agent is about to sell." });
