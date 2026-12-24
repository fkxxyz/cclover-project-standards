import { Project, main } from "./_meta/index.ts";

export const project = new Project({ name: "Trace", budget: 2000, reason_limit: null, command: "python -m knowledge" });

await main(project);
