import { Constraint } from "../_meta/index.ts";
import { one_total } from "../requirements.ts";

export const rule_15 = new Constraint({
  summary: "Rule 15 keeps the checkout page within its measured response budget of 16 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});

export const rule_16 = new Constraint({
  summary: "Rule 16 keeps the checkout page within its measured response budget of 17 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});

export const rule_17 = new Constraint({
  summary: "Rule 17 keeps the checkout page within its measured response budget of 18 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});

export const rule_18 = new Constraint({
  summary: "Rule 18 keeps the checkout page within its measured response budget of 19 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});

export const rule_19 = new Constraint({
  summary: "Rule 19 keeps the checkout page within its measured response budget of 20 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});
