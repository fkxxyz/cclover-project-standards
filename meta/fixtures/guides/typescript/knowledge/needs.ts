import { Criterion, Feature, Goal, Story, User } from "./_meta/index.ts";

export const steady = new Goal({ summary: "Changes to the project are not redone" });
export const changer = new User({ summary: "A person who has the project changed" });
export const guiding = new Feature({ summary: "Guiding a change", serves: [steady] });
export const ordered = new Story({
  summary: "A change is made in order",
  of: guiding,
  user: changer,
  want: "Get a change",
  so_that: "It is done once",
});
export const followed = new Criterion({
  summary: "An agent follows the guides",
  of: ordered,
  manual: "Watch an agent make a change",
});
