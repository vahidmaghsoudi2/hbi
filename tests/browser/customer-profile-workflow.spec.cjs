const { test, expect } = require("@playwright/test");

test("Homepage customer profile: retrieve, edit, save, and restore version history", async ({ page, request }) => {
  const api = process.env.HBI_TEST_API_URL || "http://127.0.0.1:8765/api/v1";
  const operatorResponse = await request.post(`${api}/auth/pilot-operator-token`, { data: {} });
  expect(operatorResponse.ok(), await operatorResponse.text()).toBeTruthy();
  const operatorToken = (await operatorResponse.json()).access_token;
  expect(operatorToken).toBeTruthy();

  const mobile = `09${String(Date.now()).slice(-9)}`;
  const createdResponse = await request.post(`${api}/customers/operator`, {
    headers: { Authorization: `Bearer ${operatorToken}` },
    data: { name: "آزمایش", family_name: "پروفایل", mobile },
  });
  expect(createdResponse.status(), await createdResponse.text()).toBe(201);
  const customer = await createdResponse.json();

  const profilePath = `${api}/customers/operator/${customer.customer_id}/profile`;
  const firstProfile = {
    basic_identity: { preferred_name: "آزمایش مرورگر" },
    skin_baseline: { skin_type: "مختلط", dehydration: "متوسط" },
  };
  const firstSave = await request.put(profilePath, {
    headers: { Authorization: `Bearer ${operatorToken}` },
    data: { profile: firstProfile, reason: "browser seed version" },
  });
  expect(firstSave.ok(), await firstSave.text()).toBeTruthy();

  await page.addInitScript((token) => {
    sessionStorage.setItem("hbi_admin_access_token", "pilot-browser-proof-admin-gate-token");
    sessionStorage.setItem("hbi_access_token", token);
    sessionStorage.setItem("hbi_operator_access_token", token);
  }, operatorToken);
  await page.goto("/");
  await page.getByRole("button", { name: "ورود به مشتریان" }).click();
  await page.getByRole("button", { name: "بازکردن پروفایل مشتری" }).click();
  await page.getByPlaceholder("۱۱ رقم، مانند ۰۹۱۲...").fill(mobile);
  await page.getByRole("button", { name: "جست‌وجو و بازکردن پرونده" }).click();

  await expect(page.getByRole("heading", { name: "آزمایش پروفایل" })).toBeVisible();
  await expect(page.getByText(/نسخه‌های پرونده: 1/)).toBeVisible();
  const skinType = page.locator("fieldset.pro-fieldset").filter({ hasText: "۱) مشخصات پایه پوست" }).locator("select").first();
  await expect(skinType).toHaveValue("مختلط");
  await skinType.selectOption({ label: "چرب" });
  await page.getByRole("button", { name: "ذخیره / تکمیل پرونده" }).click();
  await expect(page.getByText("پرونده با موفقیت ذخیره شد. نسخه قبلی در تاریخچه باقی ماند.")).toBeVisible();
  await expect(page.getByText(/نسخه‌های پرونده: 2/)).toBeVisible();

  await page.reload();
  await page.getByRole("button", { name: "ورود به مشتریان" }).click();
  await page.getByRole("button", { name: "بازکردن پروفایل مشتری" }).click();
  await page.getByPlaceholder("۱۱ رقم، مانند ۰۹۱۲...").fill(mobile);
  await page.getByRole("button", { name: "جست‌وجو و بازکردن پرونده" }).click();
  await expect(page.getByRole("heading", { name: "آزمایش پروفایل" })).toBeVisible();
  await expect(page.locator("fieldset.pro-fieldset").filter({ hasText: "۱) مشخصات پایه پوست" }).locator("select").first()).toHaveValue("چرب");
  await expect(page.getByText(/نسخه‌های پرونده: 2/)).toBeVisible();
  const history = page.locator("section.pro-panel").filter({ has: page.getByRole("heading", { name: "تاریخچه نسخه‌های پرونده" }) }).locator("details");
  await expect(history).toHaveCount(2);
  await history.nth(1).locator("summary").click();
  await expect(history.nth(1).getByText("نوع پوست: مختلط")).toBeVisible();
});
