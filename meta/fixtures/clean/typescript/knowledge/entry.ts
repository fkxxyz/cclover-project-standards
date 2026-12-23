import { BRIEFING_RULE, Command, Page, Section, Situation } from "./_meta/index.ts";

export const starting = new Situation({ summary: "An agent session starts in this repository." });
export const agents = new Page({
  summary: "Before any other action, run the command below and read all of it.",
  path: "AGENTS.md",
  when: starting,
  title: "Shop",
});
export const start = new Section({
  summary: "Start here",
  of: agents,
  items: [new Command("python -m knowledge"), BRIEFING_RULE],
});
