import { Project, main } from "./_meta.ts";

export const project = new Project({ name: "Shop", budget: 2000, where_budget: 200 });

await main(project);
