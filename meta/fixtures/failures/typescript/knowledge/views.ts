import { Quality, QualityKind } from "./_meta/index.ts";

export const fast = new Quality({
  summary: "Checks stay fast",
  kind: QualityKind.PERF,
  target: "Under one second",
});
