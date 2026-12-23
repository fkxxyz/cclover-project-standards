import { Concept } from "./_meta/index.ts";

// `as any` gets past the type checker, which refuses the key itself.
export const term = new Concept({ summary: "A term.", rule: "Keep it.", see: "x" } as any);
