import { describe, expect, it } from "vitest";
import { worldById } from "./worlds";

describe("released worlds", () => {
  it.each([
    ["tennessee", 41, 6, "Tennessee.json"],
    ["west-virginia", 25, 5, "WestVirginia.json"],
    ["wyoming", 31, 6, "Wyoming.json"],
    ["maine", 30, 5, "Maine.json"],
    ["new-jersey", 32, 5, "NewJersey.json"],
    ["vermont", 31, 6, "Vermont.json"],
    ["michigan", 25, 5, "Michigan.json"],
    ["georgia", 26, 4, "Georgia.json"],
    ["southern-california", 26, 6, "SouthernCalifornia.json"],
  ] as const)("includes %s with its own WorldBox map and save", (id, cities, states, file) => {
    const world = worldById(id);
    expect(world.id).toBe(id);
    expect(Object.keys(world.paths)).toHaveLength(cities);
    expect(Object.keys(world.states)).toHaveLength(states);
    expect(world.historyName).toBe(file);
    expect(world.firstYear).toBe(2026);
  });
  it("includes Colorado’s 32 WorldBox cities, five states and separate save", () => {
    const world = worldById("colorado");
    expect(world.id).toBe("colorado");
    expect(Object.keys(world.paths)).toHaveLength(32);
    expect(Object.keys(world.states)).toHaveLength(5);
    expect(world.historyName).toBe("Colorado.json");
    expect(world.firstYear).toBe(2026);
    expect(world.states["Colorado Valley"]).toContain("Denver");
    expect(world.viewBox).toBe("0 0 80 56");
  });
  it("includes Florida’s 48 cities, seven states and separate save", () => {
    const world = worldById("florida");
    expect(world.id).toBe("florida");
    expect(Object.keys(world.paths)).toHaveLength(48);
    expect(Object.keys(world.states)).toHaveLength(7);
    expect(world.historyName).toBe("Florida.json");
    expect(world.firstYear).toBe(2026);
    expect(world.states["Biscayne"]).toContain("Miami");
  });
  it("includes Alaska’s 33 WorldBox cities and separate save", () => {
    const world = worldById("alaska");
    expect(world.id).toBe("alaska");
    expect(Object.keys(world.paths)).toHaveLength(33);
    expect(Object.keys(world.states)).toHaveLength(5);
    expect(world.historyName).toBe("Alaska.json");
    expect(world.firstYear).toBe(2026);
    expect(world.states["Klondike"]).toContain("Anchorage");
  });
  it("includes Louisiana’s WorldBox cities and isolated save", () => {
    const world = worldById("louisiana");
    expect(world.id).toBe("louisiana");
    expect(Object.keys(world.paths)).toHaveLength(32);
    expect(Object.keys(world.states)).toHaveLength(6);
    expect(world.historyName).toBe("Louisiana.json");
    expect(world.firstYear).toBe(2026);
    expect(world.states["Bayou Orleans"]).toContain("New Orleans");
  });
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