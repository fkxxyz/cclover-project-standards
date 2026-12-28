import { Constraint } from "../_meta/index.ts";
import { one_total } from "../requirements.ts";

export const rule_05 = new Constraint({
  summary: "Rule 05 keeps the checkout page within its measured response budget of 6 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});

export const rule_06 = new Constraint({
  summary: "Rule 06 keeps the checkout page within its measured response budget of 7 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});

export const rule_07 = new Constraint({
  summary: "Rule 07 keeps the checkout page within its measured response budget of 8 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});

export const rule_08 = new Constraint({
  summary: "Rule 08 keeps the checkout page within its measured response budget of 9 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});

export const rule_09 = new Constraint({
  summary: "Rule 09 keeps the checkout page within its measured response budget of 10 hundred milliseconds while every catalogue page and cart total is read from the same warm cache in one session",
  because: [one_total],
  why: "Without this limit the cart total could show a price the shopper cannot pay.",
});
