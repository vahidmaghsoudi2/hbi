const { test, expect } = require("@playwright/test");

const legacyProduct = {
  product_id: "HBI-PROD-LEGACY-NULL-001",
  brand: "Legacy Brand",
  product_name: "Legacy Product With Unknown Size",
  product_line: "SKIN",
  variant: null,
  size_value: null,
  size_unit: null,
  identity_status: "NEEDS_REVIEW",
  qa_verdict: "PENDING",
  status: "DRAFT",
};

async function openNewIntake(page, products = []) {
  await page.addInitScript(() => {
    sessionStorage.setItem("hbi_admin_access_token", "nullable-identity-fixture-token");
  });

  await page.route("**/api/v1/**", async (route) => {
    const request = route.request();
    const url = new URL(request.url());
    const path = url.pathname;
    const method = request.method();

    if (path.endsWith("/auth/pilot-operator-token") && method === "POST") {
      return route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          access_token: "fixture-operator-token",
          refresh_token: "fixture-refresh-token",
          token_type: "bearer",
        }),
      });
    }

    if (path.endsWith("/products/manage") && method === "GET") {
      return route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify(products),
      });
    }

    if (path.endsWith("/evidence/") && method === "GET") {
      return route.fulfill({ status: 200, contentType: "application/json", body: "[]" });
    }

    if (path.endsWith("/reports/sales/period/today")) {
      return route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({ sale_count: 0, revenue_toman: 0, revenue_usd: 0 }),
      });
    }

    return route.fulfill({ status: 200, contentType: "application/json", body: "[]" });
  });

  await page.goto("/");
  await expect(page.getByRole("heading", { name: "فضای کاری مدیر" })).toBeVisible();
  await page.getByRole("button", { name: "ورود به مدیریت محصولات" }).click();
}

function fieldInput(page, label) {
  return page.locator("label.pro-label")
    .filter({ hasText: new RegExp(`^${label}$`, "i") })
    .locator("xpath=following-sibling::input");
}

test("new Product Intake keeps unknown variant and size empty and sends null after DuplicateCheck", async ({ page }) => {
  let duplicatePayload = null;
  let createPayload = null;
  let createCount = 0;

  await openNewIntake(page);

  await page.getByRole("button", { name: "شروع ورود محصول" }).click();
  await expect(page.getByRole("heading", { name: /ورود محصول/ })).toBeVisible();

  const variant = fieldInput(page, "variant");
  const size = fieldInput(page, "حجم");
  const unit = fieldInput(page, "واحد");

  await expect(variant).toHaveValue("");
  await expect(size).toHaveValue("");
  await expect(unit).toHaveValue("");

  // An operator-entered number is retained, but clearing it restores null semantics.
  await size.fill("25");
  await expect(size).toHaveValue("25");
  await size.fill("");
  await expect(size).toHaveValue("");

  await page.route("**/api/v1/products/duplicate-check/", async (route) => {
    duplicatePayload = route.request().postDataJSON();
    return route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        result: "NEW",
        check_id: "DUP-NULL-IDENTITY-FIXTURE-001",
        reason: "isolated nullable identity regression",
        candidates: [],
      }),
    });
  });

  await page.route("**/api/v1/products/", async (route) => {
    if (route.request().method() !== "POST") return route.continue();
    createCount += 1;
    createPayload = route.request().postDataJSON();
    return route.fulfill({
      status: 201,
      contentType: "application/json",
      body: JSON.stringify({
        product_id: "HBI-PROD-NULL-IDENTITY-FIXTURE",
        brand: createPayload.brand,
        product_name: createPayload.product_name,
        product_line: createPayload.product_line,
        variant: createPayload.variant,
        size_value: createPayload.size_value,
        size_unit: createPayload.size_unit,
        identity_status: "NEEDS_REVIEW",
        qa_verdict: "PENDING",
        status: "DRAFT",
      }),
    });
  });

  await fieldInput(page, "برند").fill("Fixture Brand");
  await fieldInput(page, "نام محصول").fill("Fixture Product — unknown package size");
  await page.locator("#product-line-select").selectOption("SKIN");

  await page.getByRole("button", { name: "بررسی تکراری بودن" }).click();
  await expect(page.getByText("بررسی تکراری: NEW", { exact: false })).toBeVisible();
  await page.getByRole("button", { name: "ثبت محصول به‌صورت Draft" }).click();
  await expect(page.getByRole("status")).toContainText("ثبت اولیه انجام شد");

  expect(duplicatePayload).toMatchObject({
    variant: null,
    size_value: null,
    size_unit: null,
  });
  expect(createCount).toBe(1);
  expect(createPayload).toMatchObject({
    brand: "Fixture Brand",
    product_name: "Fixture Product — unknown package size",
    product_line: "SKIN",
    variant: null,
    size_value: null,
    size_unit: null,
  });
});

test("the product-specific SKIN1004 P4 preset retains and submits its known 50 ml size", async ({ page }) => {
  let duplicatePayload = null;
  let createPayload = null;

  await openNewIntake(page);
  await page.getByRole("button", { name: "شروع ورود محصول" }).click();
  await expect(page.getByRole("heading", { name: /ورود محصول/ })).toBeVisible();

  await expect(fieldInput(page, "حجم")).toHaveValue("");
  await expect(fieldInput(page, "واحد")).toHaveValue("");

  await page.getByRole("button", { name: /بارگذاری پیش‌نویس پژوهشی P4 · SKIN1004/ }).click();

  await expect(fieldInput(page, "variant")).toHaveValue("");
  await expect(fieldInput(page, "حجم")).toHaveValue("50");
  await expect(fieldInput(page, "واحد")).toHaveValue("ml");
  await expect(page.getByText(/پیش‌نویس پژوهشی P4 بارگذاری شد/)).toBeVisible();

  await page.route("**/api/v1/products/duplicate-check/", async (route) => {
    duplicatePayload = route.request().postDataJSON();
    return route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({
        result: "NEW",
        check_id: "DUP-SKIN1004-P4-FIXTURE-001",
        reason: "isolated known-size preset regression",
        candidates: [],
      }),
    });
  });
  await page.route("**/api/v1/products/", async (route) => {
    if (route.request().method() !== "POST") return route.continue();
    createPayload = route.request().postDataJSON();
    return route.fulfill({
      status: 201,
      contentType: "application/json",
      body: JSON.stringify({
        product_id: "HBI-PROD-SKIN1004-P4-FIXTURE",
        ...createPayload,
        identity_status: "NEEDS_REVIEW",
        qa_verdict: "PENDING",
        status: "DRAFT",
      }),
    });
  });

  await page.getByRole("button", { name: "بررسی تکراری بودن" }).click();
  await expect(page.getByText("بررسی تکراری: NEW", { exact: false })).toBeVisible();
  await page.getByRole("button", { name: "ثبت محصول به‌صورت Draft" }).click();
  await expect(page.getByRole("status")).toContainText("ثبت اولیه انجام شد");

  expect(duplicatePayload).toMatchObject({ size_value: 50, size_unit: "ml" });
  expect(createPayload).toMatchObject({ size_value: 50, size_unit: "ml" });
});

test("editing a legacy product with null identity preserves null and does not invent clear / 50 ml", async ({ page }) => {
  let updatePayload = null;
  let updateCount = 0;

  await openNewIntake(page, [legacyProduct]);

  await page.getByRole("button", { name: "بازکردن فهرست کالاها" }).click();
  await expect(page.getByText(legacyProduct.product_name)).toBeVisible();
  await page.getByRole("button", { name: "ویرایش" }).click();
  await expect(page.getByRole("heading", { name: "ویرایش محصول" })).toBeVisible();

  await expect(fieldInput(page, "variant")).toHaveValue("");
  await expect(fieldInput(page, "حجم")).toHaveValue("");
  await expect(fieldInput(page, "واحد")).toHaveValue("");

  await page.route(`**/api/v1/products/${legacyProduct.product_id}`, async (route) => {
    if (route.request().method() !== "PATCH") return route.continue();
    updateCount += 1;
    updatePayload = route.request().postDataJSON();
    return route.fulfill({
      status: 200,
      contentType: "application/json",
      body: JSON.stringify({ ...legacyProduct, ...updatePayload }),
    });
  });

  await page.getByRole("button", { name: "تأیید و به‌روزرسانی" }).click();
  await expect(page.getByRole("status")).toContainText("به‌روزرسانی شد");

  expect(updateCount).toBe(1);
  expect(updatePayload).toMatchObject({
    variant: null,
    size_value: null,
    size_unit: null,
  });
});
