import { Project, main } from "./_meta/index.ts";

export const project = new Project({ name: "Limits", reason_limit: 2, command: "python -m knowledge" });

await main(project);
