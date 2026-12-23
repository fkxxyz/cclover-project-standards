import { Project, main } from "./_meta/index.ts";

export const project = new Project({ name: "Construction", budget: 2000, command: "python -m knowledge" });

await main(project);
