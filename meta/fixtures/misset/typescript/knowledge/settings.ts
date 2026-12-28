import { Project } from "./_meta/index.ts";

// `as any` gets past the type checker, which refuses the key itself.
export const other = new Project({ name: "Other", budgett: 2 } as any);
