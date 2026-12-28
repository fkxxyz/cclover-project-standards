import { Concept } from "./_meta/index.ts";
import { decision, fact, fast, story } from "./views.ts";

export const rule_a = new Concept({
  summary: "The app reads once",
  rule: "The app reads src/app.py once.",
  because: [decision],
  why: "Reading it twice would miss the one-second target.",
});
export const rule_b = new Concept({
  summary: "The app writes once",
  rule: "The app writes src/app.py once.",
  because: [fast],
  why: "Two writers would disagree about what the app shows.",
});
export const rule_c = new Concept({
  summary: "The app logs through one mechanism",
  rule: "The app logs src/app.py.",
  because: [fact],
  why: "The fact holds without any requirement of its own.",
});
export const rule_d = new Concept({
  summary: "The app checks through the decision",
  rule: "The app verifies src/app.py.",
  because: [fact, decision],
  why: "The decision keeps the target even when the fact alone does not.",
});

export const rule_e = new Concept({
  summary: "The app checks the page fast",
  rule: "The app checks src/app.py for the page.",
  because: [story, fast],
  why: "The page and the target both decide how the check runs.",
});
export const rule_f = new Concept({
  summary: "The app shows the page fast",
  rule: "The app serves src/app.py for the page.",
  because: [story, fast],
  why: "The page and the target both decide what the app serves.",
});
