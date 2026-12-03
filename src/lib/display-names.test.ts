import { describe, expect, it } from "vitest";
import { displayCityName, displayPersonName, displaySeatLabel } from "./display-names";

describe("display-only name cleanup", () => {
  it("removes numeric disambiguators and restores person spacing", () => {
    expect(displayPersonName("  MarySmith42  ")).toBe("Mary Smith");
    expect(displayPersonName("Robert   McDonald 123456")).toBe("Robert McDonald");
    expect(displayPersonName("Marie LeBlanc")).toBe("Marie LeBlanc");
  });
  it("preserves real suffixes and internal city capitalization", () => {
    expect(displayPersonName("John Smith Jr.")).toBe("John Smith Jr.");
    expect(displayCityName("McAllen")).toBe("McAllen");
    expect(displayCityName("McMinnville")).toBe("McMinnville");
    expect(displayCityName("LakeCharles")).toBe("Lake Charles");
    expect(displaySeatLabel("Senator | Aroostook | Seat 2")).toBe("Senator · Aroostook · Seat 2");
  });
});