import {
  Agent,
  Circumstance,
  Criterion,
  Fact,
  Feature,
  Problem,
  Quality,
  QualityKind,
  Situation,
  Story,
  User,
} from "./_meta/index.ts";
import * as goals from "./architecture/goals.ts";

export const abandoned = new Problem({ summary: "Shoppers leave when paying takes more than one page" });
export const changeable = new Quality({
  summary: "The shop stays quick and tidy to change",
  kind: QualityKind.MAINT,
});
export const fast = new Quality({
  summary: "A page answers quickly",
  kind: QualityKind.PERF,
  target: "95% of pages under 300 ms",
  refines: changeable,
});
export const shopper = new User({ summary: "A person buying from a phone" });
export const assistant = new Agent({
  summary: "An assistant automating cart checks for the shopper",
  acts_for: shopper,
  excludes: ["Submitting payments without confirmation"],
});
export const one_hand = new Circumstance({ summary: "The shopper holds the phone in one hand", user: shopper });
export const stateless = new Circumstance({
  summary: "The assistant keeps no memory between sessions",
  agent: assistant,
});
export const leaving = new Situation({ summary: "The shopper has chosen goods and is about to leave the site" });
export const slow_kills = new Fact({ summary: "Every extra second of waiting loses buyers" });
export const one_line = new Fact({ summary: "The history is read one line per commit" });
export const unnamed_unread = new Fact({ summary: "A document no object names is never read" });
export const buying = new Feature({
  summary: "Buying what is in the cart",
  serves: [() => goals.sell],
  qualities: [fast],
  excludes: ["Gift wrapping"],
});
export const paying = new Feature({ summary: "Paying for the cart", parent: buying });
export const tidy = new Quality({
  summary: "The history says what each change did",
  kind: QualityKind.MAINT,
  target: "Every commit message is one line in English",
  refines: changeable,
});
export const checkout = new Story({
  summary: "Pay for the cart in one page",
  of: paying,
  user: shopper,
  situation: leaving,
  want: "Pay without creating an account",
  so_that: "Leaving costs nothing more than the goods",
});
export const emptied = new Criterion({
  summary: "A paid cart is empty",
  of: checkout,
  tests: ["tests/test_checkout.py::test_paid_cart_is_emptied"],
});
export const thumb = new Criterion({
  summary: "Every button is reachable with the thumb",
  of: checkout,
  manual: "A person pays on a phone with one hand",
});
export const one_total = new Criterion({
  summary: "A cart total shows in one currency",
  of: checkout,
  manual: "Put two prices in the cart and read the total",
});
export const check_cart = new Story({
  summary: "Inspect cart totals in JSON",
  of: buying,
  agent: assistant,
  want: "Read cart totals as structured JSON",
  so_that: "The shopper gets verified totals before paying",
});
export const cart_json = new Criterion({
  summary: "The cart command prints totals as JSON",
  of: check_cart,
  manual: "Run the cart command with `--json`",
});
export const view_order = new Story({
  summary: "Check order status from CLI or page",
  of: buying,
  user: shopper,
  agent: assistant,
  want: "See current order status",
  so_that: "Either the shopper or the assistant can verify delivery",
});
export const order_status = new Criterion({
  summary: "Order status shows current state",
  of: view_order,
  manual: "Open the order page or run `order status`",
});
