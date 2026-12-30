import {
  Actor,
  Concept,
  Constraint,
  Criterion,
  Debt,
  Decision,
  EveryLargeModuleHasGuide,
  EveryPathHasPart,
  Fact,
  Feature,
  Goal,
  GovernanceKind,
  Module,
  Node,
  Placement,
  Point,
  Problem,
  Quality,
  Rejected,
  Scenario,
  Section,
  Source,
  Standard,
  Step,
  Story,
  Strategy,
  Term,
  User,
  field,
} from "./_meta/index.ts";

export class DirModule extends Module.with({
  prefix: field<string>(),
}) {
  override check(): string[] {
    return [];
  }

  override owns(path: string): number {
    return path.startsWith(this.prefix) ? this.prefix.length : 0;
  }
}

export class ShopperActor extends Actor {
  override check(): string[] {
    return [];
  }
}

export const blind_search = new Problem({ summary: "Sessions waste context searching large modules" });
export const fast_lookup = new Quality({ summary: "Lookup stays direct", target: "Under two queries" });
export const raw_data = new Fact({ summary: "Static dump files hold generated rows only" });
export const no_deps = new Constraint({
  summary: "Standard library only",
  because: [fast_lookup],
});
export const goal = new Goal({ summary: "Keep modules navigable", solves: [blind_search] });
export const buyer = new User({ summary: "Shopper placing orders" });
export const buying = new Feature({ summary: "Checkout", serves: [goal] });
export const checkout_story = new Story({
  summary: "Buy items",
  of: buying,
  user: buyer,
  want: "Complete checkout reliably",
  so_that: "Orders finish without manual steps",
});
export const served = new Criterion({
  summary: "Checkout completes cleanly",
  of: checkout_story,
  manual: "Run checkout flow",
});
export const workflow_std = new Standard({
  summary: "Read guide first",
  rule: "Open the module guide before searching files.",
  because: [fast_lookup],
  kind: GovernanceKind.WORKFLOW,
});
export const src_layout = new Placement({
  summary: "Source code lives under src/",
  path: "src/",
  because: [fast_lookup],
});
export const shopper = new ShopperActor({ summary: "Shopper" });
export const strategy = new Strategy({
  summary: "Index module code in module views",
  because: [goal, no_deps, fast_lookup],
});
export const pure_helpers = new Concept({
  summary: "Keep helpers pure",
  rule: "Checkout helpers take inputs and return values without global state.",
  because: [fast_lookup],
});
export const shop = new DirModule({
  summary: "Checkout implementation and helpers",
  prefix: "src/shop/",
  because: [pure_helpers, strategy],
  satisfies: [fast_lookup, checkout_story],
  entries: ["src/shop/**"],
});
export const dump = new DirModule({
  summary: "Static dump files",
  prefix: "src/dump/",
  satisfies: [checkout_story],
});
export const dump_is_data = new Decision({
  summary: "Static dump needs no developer guide",
  because: [raw_data, served],
  options: [
    new Rejected(
      "Writing a guide indexing each dump row",
      "Uniform data files carry no code flow to document.",
    ),
  ],
});
export const checkout_flow = new Scenario({
  summary: "Shopper checks out a cart",
  involves: [shopper, shop],
  serves: [served],
});
export const server = new Node({ summary: "App server", runs: [shop] });
export const split_shop = new Debt({ summary: "Split helpers by concern", concerns: [shop] });
export const cart_term = new Term({ summary: "Cart: items selected for one checkout" });

export const shop_flow = new Section({
  summary: "How checkout runs",
  of: shop,
  items: [
    new Step("Build cart and validate totals.", {
      how: "Entry constructs the cart before running helpers.",
      see: new Source("src/shop/entry.py", { symbol: "Cart" }),
    }),
    new Source("src/shop/entry.py", { role: "Checkout entry point", symbol: "checkout" }),
    new Source("src/shop/helpers/", { role: "Pure helper modules for checkout" }),
  ],
});
export const shop_pitfalls = new Section({
  summary: "Editing pitfalls",
  of: shop,
  opens: "you change checkout helpers or totals",
  items: [
    new Point("Keep helpers pure.", {
      why: "Entry replays checkout during retries.",
      see: new Source("src/shop/entry.py", { symbol: "checkout" }),
    }),
  ],
});

export const paths_guarded = new EveryPathHasPart({
  summary: "Top-level paths belong to a module",
  exclude: ["knowledge/**"],
});
export const large_modules = new EveryLargeModuleHasGuide({
  summary: "Modules over 5 files carry a code-checked guide",
  max_files: 5,
  whitelist: { "modules.dump": dump_is_data },
});
