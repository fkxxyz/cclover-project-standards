import { Project, main } from "./_meta/index.ts";

export const project = new Project({ name: "Reasons", reason_limit: 3, command: "python -m knowledge" });

await main(project);
