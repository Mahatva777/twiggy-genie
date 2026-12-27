import { expect, test } from "@playwright/test";

test("sign up, ask Genie, add a dish, confirm and track", async ({ page }) => {
  await page.goto("/");
  await page.getByLabel("Email").fill(`e2e-${Date.now()}@example.com`);
  await page.getByLabel("Password").fill("only-for-this-test");
  await page.getByRole("button", { name: "Create account" }).click();

  const prompt = page.getByLabel("Message to Genie");
  await prompt.fill("find me a dosa");
  await prompt.press("Enter");
  const chat = page.getByRole("log");
  await chat.getByRole("button", { name: /^Add .+ from .+, ₹/ }).first().click();
  await expect(chat.getByRole("button", { name: /^One more / })).toBeVisible();

  await prompt.fill("order it");
  await prompt.press("Enter");
  const panel = page.getByRole("complementary", { name: "Cart and orders" });
  await expect(panel.getByRole("heading", { name: "Check your order" })).toBeVisible();
  await expect(panel.getByText("Order placed")).toHaveCount(0); // nothing is ordered before the yes

  await chat.getByRole("button", { name: "Yes, place order" }).click();
  await expect(chat.getByText("Your order is placed.")).toBeVisible();
  await expect(panel.getByRole("heading", { name: "Order placed" })).toBeVisible();
  // The server pushes the next status, without a reload.
  await expect(panel.getByRole("heading", { name: "Restaurant accepted" })).toBeVisible({ timeout: 20_000 });
});
