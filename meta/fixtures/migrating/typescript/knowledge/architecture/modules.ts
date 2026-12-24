import { Concept, Debt, Decision, Evidence, Node } from "../_meta/index.ts";
import * as requirements from "../requirements.ts";
import { Customer, Directory } from "../types.ts";
import { monolith, sell } from "./goals.ts";

export const latency = new Evidence({
  summary: "A page renders in 120 ms on one core",
  material: "docs/measure.md",
});
export const server_side = new Decision({
  summary: "Pages are rendered on the server",
  because: [sell, latency, monolith],
  options: ["render in the browser"],
});
export const cache = new Concept({
  summary: "Reads go through a cache",
  rule: "A module reads the catalogue only through the cache.",
  because: [() => requirements.fast],
});
export const web = new Directory({
  summary: "Serves pages to shoppers",
  directory: "src/web",
  entries: ["src/web/app.py"],
  because: [server_side, cache],
  satisfies: [() => requirements.order],
});
export const shopper = new Customer({ summary: "A person who buys", uses: [web] });
export const cart = new Directory({
  summary: "Keeps a shopper's cart",
  directory: "src/web",
  parent: web,
});
export const store = new Directory({
  summary: "Keeps the catalogue",
  directory: "src/store",
  entries: ["src/store/catalogue.py"],
  because: [cache],
  satisfies: [() => requirements.fast],
});
export const host = new Node({ summary: "The machine that runs the application", runs: [web] });
export const migration_debt = new Debt({
  summary: "Migrate legacy arc42 prose to knowledge objects",
  concerns: [web],
});
