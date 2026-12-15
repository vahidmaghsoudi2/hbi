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


test("newly created SKIN drafts unlock source-attributed evidence and require one independently sourced claim per save", async ({ page }) => {
  let createPayload = null;
  const evidencePosts = [];

  await openNewIntake(page);
  await page.getByRole("button", { name: "شروع ورود محصول" }).click();
  await fieldInput(page, "برند").fill("Fixture Brand");
  await fieldInput(page, "نام محصول").fill("Fixture SKIN Evidence Intake");
  await page.locator("#product-line-select").selectOption("SKIN");

  await page.route("**/api/v1/products/duplicate-check/", async (route) => route.fulfill({
    status: 200,
    contentType: "application/json",
    body: JSON.stringify({
      result: "NEW",
      check_id: "DUP-SKIN-EVIDENCE-FIXTURE-001",
      reason: "isolated evidence intake fixture",
      candidates: [],
    }),
  }));
  await page.route("**/api/v1/products/", async (route) => {
    if (route.request().method() !== "POST") return route.continue();
    createPayload = route.request().postDataJSON();
    return route.fulfill({
      status: 201,
      contentType: "application/json",
      body: JSON.stringify({
        product_id: "HBI-PROD-SKIN-EVIDENCE-FIXTURE",
        ...createPayload,
        identity_status: "NEEDS_REVIEW",
        qa_verdict: "PENDING",
        status: "DRAFT",
      }),
    });
  });
  page.on("request", (request) => {
    if (request.method() === "POST" && request.url().includes("/research-draft")) {
      try { evidencePosts.push(request.postDataJSON()); } catch { /* no JSON body */ }
    }
  });

  await page.getByRole("button", { name: "بررسی تکراری بودن" }).click();
  await page.getByRole("button", { name: "ثبت محصول به‌صورت Draft" }).click();
  await expect(page.getByRole("status")).toContainText("ثبت اولیه انجام شد");
  expect(createPayload.product_line).toBe("SKIN");

  const skin = page.locator("fieldset").filter({ hasText: "قالب ثابت محصول پوست" });
  const sourceType = skin.locator("select").nth(1);
  const claimType = skin.locator("select").nth(2);
  const sourceReference = skin.locator("label").filter({ hasText: "نشانی یا مرجع دقیق منبع" })
    .locator("xpath=following-sibling::input");
  const useCases = skin.locator("label").filter({ hasText: "کاربردهای پوستی اعلام‌شده سازنده" })
    .locator("xpath=following-sibling::textarea");
  const warnings = skin.locator("label").filter({ hasText: "موارد منع مصرف صریح طبق منبع" })
    .locator("xpath=following-sibling::textarea");

  await expect(useCases).toBeEnabled();
  await expect(sourceType).toBeEnabled();
  await sourceType.selectOption("MANUFACTURER");
  await claimType.selectOption("MANUFACTURER_CLAIM");
  await sourceReference.fill("https://manufacturer.example/product");
  await useCases.fill("Manufacturer-stated use case");
  await warnings.fill("A separate warning claim");

  await skin.getByRole("button", { name: "ثبت باکس‌های مجاز به‌صورت پیش‌نویس" }).click();
  await expect(page.getByText(/در هر نوبت فقط یک باکس/)).toBeVisible();
  expect(evidencePosts).toHaveLength(0);

  await warnings.fill("");
  await skin.getByRole("button", { name: "ثبت باکس‌های مجاز به‌صورت پیش‌نویس" }).click();
  await expect(page.getByRole("status")).toContainText("پیش‌نویس ادعا ثبت شد");
  expect(evidencePosts).toHaveLength(1);
  const firstBatch = evidencePosts[0].assertions || evidencePosts[0];
  expect(firstBatch).toHaveLength(1);
  expect(firstBatch[0]).toMatchObject({
    source_type: "MANUFACTURER",
    source_reference: "https://manufacturer.example/product",
    claim_type: "MANUFACTURER_CLAIM",
    field: "known_use_cases",
  });

  await expect(sourceReference).toHaveValue("");
  await expect(sourceType).toHaveValue("");
  await expect(claimType).toHaveValue("UNKNOWN");

  await warnings.fill("Peer-reviewed safety caution");
  await sourceType.selectOption("PEER_REVIEWED");
  await claimType.selectOption("EVIDENCE");
  await sourceReference.fill("https://doi.org/10.0000/fixture");
  await skin.getByRole("button", { name: "ثبت باکس‌های مجاز به‌صورت پیش‌نویس" }).click();
  await expect(page.getByRole("status")).toContainText("پیش‌نویس ادعا ثبت شد");
  expect(evidencePosts).toHaveLength(2);
  const secondBatch = evidencePosts[1].assertions || evidencePosts[1];
  expect(secondBatch).toHaveLength(1);
  expect(secondBatch[0]).toMatchObject({
    source_type: "PEER_REVIEWED",
    source_reference: "https://doi.org/10.0000/fixture",
    claim_type: "EVIDENCE",
    field: "contraindications",
  });
});


test("limited text extraction leaves unrecognized brand and category empty instead of guessing", async ({ page }) => {
  await openNewIntake(page);
  await page.getByRole("button", { name: "شروع ورود محصول" }).click();
  await page.locator("#intro-raw").fill(
    "ACM Dépiwhite Crème Anti-taches Zones Sensibles & Intimes 50 ml"
  );

  await page.getByRole("button", { name: "استخراج محدود اطلاعات از متن" }).click();

  await expect(fieldInput(page, "برند")).toHaveValue("");
  await expect(fieldInput(page, "دسته")).toHaveValue("");
  await expect(fieldInput(page, "حجم")).toHaveValue("50");
  await expect(fieldInput(page, "واحد")).toHaveValue("ml");
  await expect(page.getByRole("status")).toContainText("این قابلیت AI یا پژوهش خودکار نیست");
});
