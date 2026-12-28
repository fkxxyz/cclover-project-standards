import { BRIEFING_RULE, Code, Page, Section, Situation } from "./_meta/index.ts";
import { check_cart, view_order } from "./requirements.ts";

export const starting = new Situation({ summary: "An agent session starts in this repository." });
export const agents = new Page({
  summary: "Before any other action, run the command below and read all of it.",
  path: "AGENTS.md",
  when: starting,
  title: "Shop",
  serves: [check_cart, view_order],
});
export const start = new Section({
  summary: "Start here",
  of: agents,
  items: [new Code("bash", ["python -m knowledge"]), BRIEFING_RULE],
});
