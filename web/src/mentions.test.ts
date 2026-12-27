import { describe, expect, it } from "vitest";
import type { SeenDish } from "./api";
import { mentioned } from "./mentions";

function dish(id: string, name: string, restaurant = "Dosa Hub 1", price = 200): SeenDish {
  return { id, name, restaurant, price, veg_type: "veg", spice_level: 1, allergens: [], rating: 4, eta_minutes: 25 };
}
const ids = (reply: string, seen: SeenDish[]) => mentioned(reply, seen).map((d) => d.id);

describe("dishes named in a reply", () => {
  it("does not find a short name inside a longer one", () => {
    const seen = [dish("D1", "Masala Dosa"), dish("D2", "Mysore Masala Dosa")];
    expect(ids("I found a Mysore Masala Dosa for you.", seen)).toEqual(["D2"]);
    expect(ids("Mysore Masala Dosa or Masala Dosa?", seen)).toEqual(["D2", "D1"]);
  });

  it("finds a dish when Genie leaves out its size", () => {
    expect(ids("How about the **Kadai Paneer**?", [dish("D1", "Kadai Paneer (Regular)")])).toEqual(["D1"]);
  });

  it("uses the restaurant, before or after the name, when several dishes share a name", () => {
    const seen = [dish("D1", "Idli", "Dosa Hub 1"), dish("D2", "Idli", "Tadka Cafe 2")];
    expect(ids("Idli from Dosa Hub 1", seen)).toEqual(["D1"]);
    expect(ids("Idli from Tadka Cafe 2", seen)).toEqual(["D2"]);
    expect(ids("Dosa Hub 1 has Idli", seen)).toEqual(["D1"]);
  });

  it("uses the price when the restaurant is the same", () => {
    const seen = [dish("D1", "Idli", "Dosa Hub 1", 1150), dish("D2", "Idli", "Dosa Hub 1", 90)];
    expect(ids("Idli for ₹1,150", seen)).toEqual(["D1"]);
    expect(ids("Idli for ₹90", seen)).toEqual(["D2"]);
  });

  it("matches whole words only", () => {
    expect(ids("We have idlis and a midlife menu.", [dish("D1", "Idli")])).toEqual([]);
  });

  it("keeps the order of the reply and shows six dishes at most", () => {
    const names = ["Upma", "Vada", "Idli", "Poha", "Pongal", "Uttapam", "Kheer"];
    const seen = names.map((name, i) => dish(`D${i}`, name));
    expect(ids(names.toReversed().join(", "), seen)).toEqual(["D6", "D5", "D4", "D3", "D2", "D1"]);
  });
});
