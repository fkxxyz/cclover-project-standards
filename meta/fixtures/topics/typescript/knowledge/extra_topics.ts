import { Topic } from "./_meta/index.ts";
import * as requirements from "./requirements.ts";

export const shared = new Topic({
  summary: "The second concern named shared, read when checking that colliding short names stay distinct.",
  holds: [requirements.tidy],
});
