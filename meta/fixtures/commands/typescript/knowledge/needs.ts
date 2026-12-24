import { Criterion, Feature, Goal, Situation, Story, User } from "./_meta/index.ts";

export const steady = new Goal({ summary: "Stock stays right" });
export const keeper = new User({ summary: "A shopkeeper" });
export const counting = new Feature({ summary: "Counting stock", serves: [steady] });
export const count = new Story({ summary: "Count the stock", of: counting, user: keeper, want: "Count", so_that: "Nothing runs out" });
export const counted = new Criterion({ summary: "The count is right", of: count, manual: "Count a shelf" });
export const busy = new Situation({ summary: "An agent is about to count stock." });
