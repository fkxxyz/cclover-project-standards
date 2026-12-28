import { Debt, Decision, Evidence, Node, Rejected, Scenario } from "../_meta/index.ts";
import * as requirements from "../requirements.ts";
import { Customer, Directory, Practice } from "../types.ts";
import { monolith, shopper } from "./goals.ts";

export const latency = new Evidence({
  summary: "A page renders in 120 ms on one core",
  material: "docs/measure.md",
});
export const server_side = new Decision({
  summary: "Pages are rendered on the server",
  because: [latency, monolith, () => requirements.slow_kills, () => requirements.fast],
  why: "Rendering in the browser waits on each shopper's device, so pages would miss their 300 ms target.",
  options: [
    new Rejected(
      "render in the browser",
      "The browser waits for scripts before the page shows, and every extra second loses buyers.",
      { see: latency },
    ),
    new Rejected("static HTML files", "Cart totals must reflect live stock on each load.", { see: latency }),
  ],
});
export const cache = new Practice({
  summary: "Reads go through a cache",
  rule: "A module reads the catalogue only through the cache.",
  because: [() => requirements.fast],
  why: "Without the cache every page reads the catalogue, and a page would miss its 300 ms target.",
});
export const store = new Directory({
  summary: "Keeps the catalogue",
  directory: "src/store",
  entries: ["src/store/catalogue.py"],
  because: [cache],
  satisfies: [() => requirements.fast, () => requirements.buying, () => requirements.tidy],
});
export const stock = new Directory({
  summary: "Counts what is on the shelves",
  directory: "src/store",
  parent: store,
});
export const web = new Directory({
  summary: "Serves pages to shoppers",
  directory: "src/web",
  entries: ["src/web/app.py"],
  depends_on: [store],
  because: [server_side, cache],
  satisfies: [() => requirements.checkout],
});
export const cart = new Directory({
  summary: "Keeps a shopper's cart",
  directory: "src/web",
  parent: web,
  satisfies: [() => requirements.check_cart, () => requirements.view_order],
});
export const web_customer = new Customer({ summary: "A customer of the web application", uses: [web] });
export const price = new Directory({
  summary: "Prices a cart",
  directory: "src/web",
  parent: cart,
  depends_on: [stock],
});
export const pay = new Scenario({
  summary: "A shopper pays",
  involves: [shopper, web, store],
  serves: [() => requirements.emptied],
});
export const host = new Node({ summary: "The machine that runs the application", runs: [web] });
export const slow_start = new Debt({ summary: "The catalogue loads on every start", concerns: [store] });
