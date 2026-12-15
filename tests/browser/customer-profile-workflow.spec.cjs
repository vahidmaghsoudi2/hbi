const { test, expect } = require("@playwright/test");

test("Homepage customer profile: create, save, retrieve, edit, and restore version history", async ({ page }) => {
  const mobile = `09${String(Date.now()).slice(-9)}`;
  await page.addInitScript(() => {
    sessionStorage.setItem("hbi_admin_access_token", "pilot-browser-proof-admin-gate-token");
  });

  await page.goto("/");
  await page.getByRole("button", { name: "ورود به مشتریان" }).click();
  await page.getByRole("button", { name: "بازکردن پروفایل مشتری" }).click();
  await page.getByRole("button", { name: "ثبت مشتری جدید" }).click();

  await page.getByPlaceholder("نام", { exact: true }).fill("آزمایش");
  await page.getByPlaceholder("نام خانوادگی", { exact: true }).fill("پروفایل");
  await page.getByPlaceholder("۰۹۱۲۳۴۵۶۷۸۹", { exact: true }).fill(mobile);
  await page.getByRole("button", { name: "ایجاد پرونده مشتری" }).click();

  await expect(page.getByRole("heading", { name: "آزمایش پروفایل" })).toBeVisible();
  const skinType = page.locator("fieldset.pro-fieldset").filter({ hasText: "۱) مشخصات پایه پوست" }).locator("select").first();
  await skinType.selectOption({ label: "مختلط" });
  await page.getByRole("button", { name: "ذخیره / تکمیل پرونده" }).click();
  await expect(page.getByText("پرونده با موفقیت ذخیره شد و نمای جاری با نسخه ثبت‌شده همگام شد.")).toBeVisible();
  await expect(page.getByText(/نسخه‌های پرونده: 1/)).toBeVisible();

  await skinType.selectOption({ label: "چرب" });
  await page.getByRole("button", { name: "ذخیره / تکمیل پرونده" }).click();
  await expect(page.getByText("پرونده با موفقیت ذخیره شد و نمای جاری با نسخه ثبت‌شده همگام شد.")).toBeVisible();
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

  await page.getByRole("button", { name: "منوی اصلی" }).click();
  await page.getByRole("button", { name: "ورود به مشاوره" }).click();
  await page.getByRole("button", { name: "شروع مشاوره" }).click();
  await page.getByPlaceholder("۱۱ رقم، ۰۹...").fill(mobile);
  await page.getByRole("button", { name: "بازیابی سابقه و پروفایل دائمی" }).click();
  await expect(page.getByRole("heading", { name: "خلاصه پرونده قبلی برای اپراتور" })).toBeVisible();
  await page.getByText("۲. مشخصات پایه پوست").click();
  await expect(page.getByText("نوع پوست: چرب")).toBeVisible();
});
