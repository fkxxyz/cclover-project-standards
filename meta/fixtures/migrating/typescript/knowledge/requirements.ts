import { Criterion, Fact, Quality } from "./_meta/index.ts";

export const fast = new Quality({ summary: "A page answers quickly" });
export const one_minute = new Criterion({
  summary: "No reader needs rows finer than one minute",
  provisional: true,
});
export const searches_miss = new Fact({
  summary: "A search finds only what one thought to look for",
  provisional: true,
});
export const one_line = new Fact({
  summary: "The history is read one line per commit",
  provisional: true,
});
