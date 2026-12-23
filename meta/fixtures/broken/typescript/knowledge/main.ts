import { Project, main } from "./_meta/index.ts";

export const project = new Project({ name: "Broken", budget: 50, check_timeout: 0.3, command: "python -m knowledge" });

await main(project);
