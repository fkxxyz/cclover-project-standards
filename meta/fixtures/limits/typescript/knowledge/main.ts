import { Project, main } from "./_meta.ts";

export const project = new Project({ name: "Limits", budget: 2000, reason_limit: 2 });

await main(project);
