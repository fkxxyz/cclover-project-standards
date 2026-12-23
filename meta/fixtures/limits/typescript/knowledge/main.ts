import { Project, main } from "./_meta/index.ts";

export const project = new Project({ name: "Limits", budget: 2000, where_budget: 100, reason_limit: 2, command: "python -m knowledge" });

await main(project);
