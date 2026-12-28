import { Constraint } from "../_meta/index.ts";
import { one_total } from "../requirements.ts";

export const rule_25 = new Constraint({
  summary: "Rule 25 keeps the checkout page within its measured response budget of 26 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});

export const rule_26 = new Constraint({
  summary: "Rule 26 keeps the checkout page within its measured response budget of 27 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});

export const rule_27 = new Constraint({
  summary: "Rule 27 keeps the checkout page within its measured response budget of 28 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});

export const rule_28 = new Constraint({
  summary: "Rule 28 keeps the checkout page within its measured response budget of 29 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});

export const rule_29 = new Constraint({
  summary: "Rule 29 keeps the checkout page within its measured response budget of 30 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});
