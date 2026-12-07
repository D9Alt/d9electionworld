import { describe, expect, it } from "vitest";
import { worldRules } from "./world-quirks";

describe("world rules", () => {
  it("gives NorCal no special rules", () => expect(worldRules("norcal")).toEqual([]));
  it("describes one-term governor states", () => expect(worldRules("georgia")).toEqual(["Blue Ridge governors are limited to 1 term"]));
  it("describes congressional term limits", () => expect(worldRules("michigan")).toEqual(["Representatives are limited to 6 terms", "Senators are limited to 2 terms"]));
  it("describes presidential-year governor elections", () => expect(worldRules("west-virginia")).toContain("Governors are elected in presidential years"));
  it("keeps South Carolina's unlimited executives", () => expect(worldRules("south-carolina")).toEqual(["No term limits for President or Governors"]));
});
