// The whole app against a fake server. Only fetch and what jsdom lacks are replaced.
import { cleanup, render, screen, waitFor, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { afterEach, beforeEach, expect, it, vi } from "vitest";
import type { Cart, ChatEvent, SeenDish, Step } from "./api";
import { App } from "./App";

const ME = { email: "a@example.com", name: "Asha", city: "Bengaluru", area: "City centre", address_line: "1 Main Road", diet: "veg", allergens: [], budget: null };
const IDLI: SeenDish = { id: "D0010", name: "Idli Sambar", restaurant: "Dosa Hub 1", price: 120, veg_type: "veg", spice_level: 1, allergens: [], rating: 4.5, eta_minutes: 20 };
const DOSA: SeenDish = { ...IDLI, id: "D0011", name: "Masala Dosa", price: 150 };

function cartWith(...dishes: SeenDish[]): Cart {
  return {
    restaurant: null,
    items: dishes.map((d) => ({ dish_id: d.id, name: d.name, quantity: 1, unit_price: d.price, line_total: d.price, veg_type: "veg" as const })),
    total: dishes.reduce((sum, d) => sum + d.price, 0),
    eta_minutes: 20, allergens_avoided: [], chat_allergens: [], max_total: null, blocking_issues: [], warnings: [],
  };
}
const step = (name: string, dishes?: SeenDish[]): Step => ({ id: `s-${name}`, name, args: {}, ok: true, summary: `Did ${name}`, error: null, dishes });
const search = step("search_restaurants", [IDLI, DOSA]);
/** The two events of one tool call, as the server sends them. */
const used = (step: Step, result: unknown): ChatEvent[] => [
  { type: "tool_start", id: step.id, name: step.name },
  { type: "tool_end", ...step, result },
];
const preview = (id: string, cart: Cart) => used(step("preview_order"), { confirmation_id: id, cart });
const reply = (text: string, ...events: ChatEvent[]): ChatEvent[] => [{ type: "start", conversation_id: "c1" }, ...events, { type: "text", text }, { type: "done" }];

interface Call {
  method: string;
  path: string;
  body: Record<string, unknown> | null;
}
let calls: Call[];
let cart: Cart;
let history: { role: string; text: string; trace: Step[] }[];
let replies: ChatEvent[][];
let onAdd: () => Response;

const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status });
const requests = (method: string, path: string) => calls.filter((c) => c.method === method && c.path === path);

function answer({ method, path, body }: Call): Response {
  switch (`${method} ${path.split("?")[0]}`) {
    case "GET /api/me": return json(ME);
    case "GET /api/chat": return json({ conversation_id: history.length ? "c1" : null, messages: history });
    case "GET /api/cart": return json(cart);
    case "GET /api/orders": return json({ orders: [], favourites: [] });
    case "GET /api/search": return json({ results: [], matching_dishes: 0, hidden: { allergen: 0, allergens_involved: [], diet: 0 } });
    case "POST /api/cart/items": return onAdd();
    case "DELETE /api/cart":
      cart = cartWith();
      return json(cart);
    case "POST /api/chat":
      return new Response(replies.shift()!.map((e) => `data: ${JSON.stringify(e)}\n\n`).join(""));
  }
  throw new Error(`No answer for ${method} ${path} ${JSON.stringify(body)}`);
}

class Observer {
  observe() {}
  disconnect() {}
}

beforeEach(() => {
  calls = [];
  cart = cartWith();
  history = [];
  replies = [];
  onAdd = () => json((cart = cartWith(IDLI)));
  vi.stubGlobal("fetch", async (path: string, init: RequestInit = {}) => {
    const call = { method: init.method ?? "GET", path, body: init.body ? JSON.parse(init.body as string) : null };
    calls.push(call);
    return answer(call);
  });
  vi.stubGlobal("IntersectionObserver", Observer);
  vi.stubGlobal("ResizeObserver", Observer);
  vi.stubGlobal("matchMedia", () => ({ matches: false }));
  vi.stubGlobal("scrollTo", () => {});
});
afterEach(() => {
  cleanup();
  vi.unstubAllGlobals();
});

async function ask(text: string) {
  await userEvent.type(await screen.findByLabelText("Message to Genie"), `${text}{Enter}`);
}
const addIdli = { name: "Add Idli Sambar from Dosa Hub 1, ₹120" };
const yes = { name: "Yes, place order" };

it("adds the dish that Genie names", async () => {
  replies = [reply("Try the Idli Sambar.", ...used(search, {}))];
  render(<App />);
  await ask("breakfast");
  await userEvent.click(await screen.findByRole("button", addIdli));
  expect(requests("POST", "/api/cart/items").map((c) => c.body)).toEqual([{ dish_id: "D0010" }]);
  expect(screen.queryByRole("button", { name: /^Add Masala Dosa/ })).toBeNull(); // it was not named
  expect(await within(screen.getByRole("log")).findByRole("button", { name: "One more Idli Sambar" })).toBeTruthy();
});

it("shows earlier messages and their Add buttons after a reload", async () => {
  history = [
    { role: "user", text: "breakfast please", trace: [] },
    { role: "genie", text: "Try the Masala Dosa.", trace: [search] },
  ];
  render(<App />);
  expect(await screen.findByText("breakfast please")).toBeTruthy();
  await userEvent.click(screen.getByRole("button", { name: "Add Masala Dosa from Dosa Hub 1, ₹150" }));
  expect(requests("POST", "/api/cart/items")[0]!.body).toEqual({ dish_id: "D0011" });
});

it("orders only from the button of the current confirmation", async () => {
  cart = cartWith(IDLI);
  replies = [reply("Shall I order the Idli Sambar?", ...preview("cnf_1", cart)), reply("Again?", ...preview("cnf_2", cart)), reply("Not yet.")];
  render(<App />);
  await ask("idli");
  await screen.findByRole("button", yes);
  await ask("show me again");
  await screen.findByText("Again?");
  await waitFor(() => expect(screen.getAllByRole("button", yes)).toHaveLength(1)); // not under the old reply
  await userEvent.click(screen.getByRole("button", yes));
  await screen.findByText("Not yet.");
  expect(requests("POST", "/api/chat").at(-1)!.body).toEqual({ message: "Yes, place the order", conversation_id: "c1" });
});

it("takes the confirm button away when the cart changes", async () => {
  cart = cartWith(DOSA);
  replies = [reply("Shall I order? There is also Idli Sambar.", ...used(search, {}), ...preview("cnf_1", cart))];
  onAdd = () => json((cart = cartWith(DOSA, IDLI)));
  render(<App />);
  await ask("dosa");
  await screen.findByRole("button", yes);
  await userEvent.click(screen.getByRole("button", addIdli));
  // The chat is still there, and only the button is gone.
  expect(await within(screen.getByRole("log")).findByRole("button", { name: "One more Idli Sambar" })).toBeTruthy();
  expect(screen.queryByRole("button", yes)).toBeNull();
});

it("clears a cart from another restaurant only after the user agrees", async () => {
  cart = cartWith(DOSA);
  history = [{ role: "genie", text: "Try the Idli Sambar.", trace: [search] }];
  onAdd = () =>
    cart.items.length ? json({ error: { code: "DIFFERENT_RESTAURANT", message: "Only one." } }, 400) : json((cart = cartWith(IDLI)));
  render(<App />);
  await userEvent.click(await screen.findByRole("button", addIdli));
  const agree = await screen.findByRole("button", { name: "Clear cart and add Idli Sambar" });
  expect(requests("DELETE", "/api/cart")).toHaveLength(0);
  await userEvent.click(agree);
  await waitFor(() => expect(requests("POST", "/api/cart/items")).toHaveLength(2));
  expect(requests("DELETE", "/api/cart")).toHaveLength(1);
});

it("reads the cart and orders again when the connection is lost", async () => {
  replies = [[{ type: "start", conversation_id: "c1" }, { type: "tool_start", id: "s1", name: "place_order" }]]; // no end
  render(<App />);
  await screen.findByLabelText("Message to Genie");
  await waitFor(() => expect(requests("GET", "/api/orders").length).toBeGreaterThan(0));
  const before = { cart: requests("GET", "/api/cart").length, orders: requests("GET", "/api/orders").length };
  await ask("yes");
  expect(await screen.findByText(/The connection was lost\. Check your cart and orders/)).toBeTruthy();
  await waitFor(() => {
    expect(requests("GET", "/api/orders").length).toBeGreaterThan(before.orders);
    expect(requests("GET", "/api/cart").length).toBeGreaterThan(before.cart);
  });
});
