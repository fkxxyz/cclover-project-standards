import { Constraint } from "../_meta/index.ts";
import { one_total } from "../requirements.ts";

export const rule_20 = new Constraint({
  summary: "Rule 20 keeps the checkout page within its measured response budget of 21 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});

export const rule_21 = new Constraint({
  summary: "Rule 21 keeps the checkout page within its measured response budget of 22 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});

export const rule_22 = new Constraint({
  summary: "Rule 22 keeps the checkout page within its measured response budget of 23 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});

export const rule_23 = new Constraint({
  summary: "Rule 23 keeps the checkout page within its measured response budget of 24 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});

export const rule_24 = new Constraint({
  summary: "Rule 24 keeps the checkout page within its measured response budget of 25 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});
