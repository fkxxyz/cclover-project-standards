import { Guide, Page, Point, Section, Situation } from "./_meta/index.ts";

declare const nothing: never;

export const working = new Situation({ summary: "An agent works here." });
export const dangling = new Guide({ summary: "Cites what does not exist.", title: "Dangling", when: working });
export const steps = new Section({
  summary: "Steps",
  of: dangling,
  items: [new Point("Look.", { see: () => nothing })],
});
export const page = new Page({ summary: "Cites it too.", path: "PAGE.md", title: "Page", when: working });
export const body = new Section({ summary: "Body", of: page, items: [new Point("Look.", { see: () => nothing })] });
