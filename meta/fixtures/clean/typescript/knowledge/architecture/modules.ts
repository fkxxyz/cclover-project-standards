import {
  Concept,
  Debt,
  Decision,
  Document,
  Evidence,
  EveryFileIsDocument,
  Node,
  Rejected,
  Scenario,
} from "../_meta.ts";
import * as requirements from "../requirements.ts";
import { Directory } from "../types.ts";
import { monolith, sell, shopper } from "./goals.ts";

export const latency = new Evidence({
  summary: "A page renders in 120 ms on one core",
  material: "docs/measure.md",
});
export const server_side = new Decision({
  summary: "Pages are rendered on the server",
  because: [sell, latency, monolith, () => requirements.slow_kills],
  options: [
    "render in the browser",
    new Rejected("static HTML files", {
      why: "Cart totals must reflect live stock on each load.",
      see: latency,
    }),
  ],
});
export const cache = new Concept({
  summary: "Reads go through a cache",
  rule: "A module reads the catalogue only through the cache.",
  because: [() => requirements.fast],
});
export const store = new Directory({
  summary: "Keeps the catalogue",
  directory: "src/store",
  because: [cache],
  satisfies: [() => requirements.fast],
});
export const stock = new Directory({
  summary: "Counts what is on the shelves",
  directory: "src/store",
  parent: store,
});
export const web = new Directory({
  summary: "Serves pages to shoppers",
  directory: "src/web",
  depends_on: [store],
  because: [server_side, cache],
  satisfies: [() => requirements.checkout],
});
export const cart = new Directory({
  summary: "Keeps a shopper's cart",
  directory: "src/web",
  parent: web,
});
export const price = new Directory({
  summary: "Prices a cart",
  directory: "src/web",
  parent: cart,
  depends_on: [stock],
});
export const pay = new Scenario({
  summary: "A shopper pays",
  involves: [shopper, web, store],
  serves: [() => requirements.checkout],
});
export const host = new Node({ summary: "The machine that runs the application", runs: [web] });
export const slow_start = new Debt({ summary: "The catalogue loads on every start", concerns: [store] });
export const guide = new Document({
  summary: "How to run the shop",
  path: "docs/guide.md",
  when: "before starting the application",
  because: server_side,
});
export const every_doc = new EveryFileIsDocument({
  summary: "Every file under docs is named by an object",
  glob: "docs/*.md",
  because: [() => requirements.unnamed_unread],
});
