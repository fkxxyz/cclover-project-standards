import { Criterion, Fact, Feature, Quality, Story, User } from "./_meta/index.ts";
import * as goals from "./architecture/goals.ts";

export const fast = new Quality({ summary: "A page answers quickly" });
export const one_minute = new Criterion({
  summary: "No reader needs rows finer than one minute",
  provisional: true,
  manual: "Read the finest row",
});
export const searches_miss = new Fact({
  summary: "A search finds only what one thought to look for",
  provisional: true,
});
export const one_line = new Fact({
  summary: "The history is read one line per commit",
  provisional: true,
});
export const shopper = new User({ summary: "A person buying from the shop" });
export const selling = new Feature({ summary: "Buying goods", serves: [() => goals.sell] });
export const order = new Story({
  summary: "Order goods",
  of: selling,
  user: shopper,
  want: "Order goods",
  so_that: "The goods arrive",
});
export const ordered = new Criterion({
  summary: "An order is recorded",
  of: order,
  manual: "Place an order and read it back",
});
