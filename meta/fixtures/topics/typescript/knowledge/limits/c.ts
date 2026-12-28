import { Constraint } from "../_meta/index.ts";
import { one_total } from "../requirements.ts";

export const rule_10 = new Constraint({
  summary: "Rule 10 keeps the checkout page within its measured response budget of 11 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});

export const rule_11 = new Constraint({
  summary: "Rule 11 keeps the checkout page within its measured response budget of 12 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});

export const rule_12 = new Constraint({
  summary: "Rule 12 keeps the checkout page within its measured response budget of 13 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});

export const rule_13 = new Constraint({
  summary: "Rule 13 keeps the checkout page within its measured response budget of 14 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});

export const rule_14 = new Constraint({
  summary: "Rule 14 keeps the checkout page within its measured response budget of 15 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});
