import { describe } from "vitest";
import { checkRide } from "./runawayCartChecks";

describe("the first rides", () => {
  for (const name of [
    "The Pit Head",
    "The Long Drop",
    "The Water Wheels",
    "The Bell Line",
    "The Hanging Track",
  ])
    checkRide(name);
});
