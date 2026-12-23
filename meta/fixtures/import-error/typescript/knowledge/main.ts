import { Project, main } from "./_meta/index.ts";

export const project = new Project({ name: "Import", budget: 100, command: "python -m knowledge" });

await main(project);
