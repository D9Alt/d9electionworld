import { describe, expect, it } from "vitest";
import { worldById } from "./worlds";

describe("released worlds", () => {
  it("includes Pennsylvania’s 35 WorldBox cities and Amish Autonomous geography", () => {
    const world = worldById("pennsylvania");
    expect(world.id).toBe("pennsylvania");
    expect(Object.keys(world.paths)).toHaveLength(35);
    expect(world.states["Amish Autonomous Region"]).toEqual(["Lancaster"]);
    expect(world.historyName).toBe("Pennsylvania.json");
    expect(world.firstYear).toBe(2026);
  });
  it("keeps Indiana saves and its starting year while releasing it fully", () => {
    const world = worldById("indiana");
    expect(world.id).toBe("indiana");
    expect(world.beta).not.toBe(true);
    expect(world.historyName).toBe("Indiana.json");
    expect(world.firstYear).toBe(2028);
  });
  it("starts Texas at 2026 with all 42 city boundaries and Republican-directed PVI", () => {
    const world = worldById("texas");
    expect(world.id).toBe("texas");
    expect(world.firstYear).toBe(2026);
    expect(world.historyName).toBe("Texas.json");
    expect(Object.keys(world.paths)).toHaveLength(42);
    expect(world.pviParty).toBe("Republican");
  });
});