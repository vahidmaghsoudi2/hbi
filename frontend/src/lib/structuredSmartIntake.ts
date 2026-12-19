/**
 * Structured smart-intake parser for ProductIntakePanel.
 * Preferred paste format (one field per line):
 *
 * نوع: ضدآفتاب
 * برند: پرودرما
 * خاصیت: ضدلک بی‌رنگ
 * SPF: 50
 * حجم: 40 گرم
 * قیمت: 950
 * تعداد: 12
 *
 * Price/qty are hints for the Purchase step after identity is saved.
 */

export type StructuredIntakeResult = {
  brand: string;
  product_name: string;
  product_line: string;
  variant: string;
  size_value: number;
  size_unit: string;
  spf: string;
  category: string;
  purchase_price_toman?: number;
  stock_quantity?: number;
  structured: boolean;
};

function cleanIdentityText(value: string): string {
  return String(value || "")
    .replace(/\s+/g, " ")
    .replace(/\b(داریم|هست|است|می‌باشد|مي‌باشد)\b/g, " ")
    .replace(/\s+/g, " ")
    .trim();
}

export function parseStructuredSmartIntake(raw: string): StructuredIntakeResult {
  const text = raw.trim();
  const empty: StructuredIntakeResult = {
    brand: "",
    product_name: "",
    product_line: "",
    variant: "",
    size_value: 0,
    size_unit: "",
    spf: "",
    category: "",
    structured: false,
  };

  const labels: Record<string, string> = {};
  for (const line of text.split(/\r?\n+/)) {
    const m = line.match(
      /^\s*(نوع|قالب|برند|brand|خاصیت|ویژگی|رنگ|variant|spf|SPF|حجم|قیمت|تعداد|قیمت\s*خرید)\s*[:：=\-]?\s*(.+)\s*$/i
    );
    if (m) labels[m[1].replace(/\s+/g, "").toLowerCase()] = m[2].trim();
  }

  if (Object.keys(labels).length < 2) {
    return empty;
  }

  const brand = labels["برند"] || labels["brand"] || "";
  const kind = labels["نوع"] || labels["قالب"] || "";
  const props = labels["خاصیت"] || labels["ویژگی"] || "";
  const color = labels["رنگ"] || labels["variant"] || "";
  const spfRaw = labels["spf"] || "";
  const sizeRaw = labels["حجم"] || "";
  const priceRaw = labels["قیمت"] || labels["قیمتخرید"] || "";
  const qtyRaw = labels["تعداد"] || "";

  const result: StructuredIntakeResult = { ...empty, structured: true };
  result.brand = cleanIdentityText(brand).slice(0, 60);

  const spfNum = (spfRaw.match(/\d+\+?/) || [])[0] || (text.match(/SPF\s*(\d+\+?)/i) || [])[1];
  result.spf = spfNum ? `SPF ${spfNum}` : "";

  if (sizeRaw) {
    const sm = sizeRaw.match(/(\d+(?:\.\d+)?)\s*(ml|میلی[\s‌]*لیتر|گرم|g\b)?/i);
    if (sm) {
      result.size_value = parseFloat(sm[1]);
      result.size_unit = sm[2] && /گرم|\bg\b/i.test(sm[2]) ? "g" : sm[2] ? "ml" : "";
    }
  }

  const colorAll = `${color} ${props} ${text}`;
  if (/بژ\s*تیره|dark/i.test(colorAll)) result.variant = "dark_beige";
  else if (/بژ\s*طبیعی|natural/i.test(colorAll)) result.variant = "natural_beige";
  else if (/بژ\s*روشن|light\s*beige/i.test(colorAll)) result.variant = "light_beige";
  else if (/رنگی|tint/i.test(colorAll)) result.variant = "tinted";
  else if (/بی[\s‌]*رنگ|بدون[\s‌]*رنگ|clear|invisible/i.test(colorAll)) result.variant = "clear";

  if (/ضد\s*آفتاب|ضدآفتاب|sunscreen/i.test(kind) || result.spf) {
    result.product_line = "SKIN";
    if (/لک|روشن/i.test(props)) result.category = "ضدآفتاب ضدلک صورت";
    else if (result.variant && result.variant !== "clear") result.category = "ضدآفتاب رنگی صورت";
    else result.category = "ضدآفتاب صورت";
  }

  const nameParts = [
    kind || (result.spf ? "ضدآفتاب" : ""),
    result.brand ? `برند ${result.brand}` : "",
    props,
    result.variant === "clear"
      ? "بی‌رنگ"
      : result.variant === "light_beige"
        ? "رنگی بژ روشن"
        : result.variant === "natural_beige"
          ? "رنگی بژ طبیعی"
          : result.variant === "dark_beige"
            ? "رنگی بژ تیره"
            : result.variant === "tinted"
              ? "رنگی"
              : "",
    result.spf,
    result.size_value
      ? `${result.size_value}${result.size_unit === "g" ? " گرم" : result.size_unit === "ml" ? " میل" : ""}`
      : "",
  ]
    .map((x) => x.trim())
    .filter(Boolean);
  result.product_name = nameParts.join(" ").replace(/\s+/g, " ").slice(0, 120);

  const priceN = parseInt(String(priceRaw).replace(/[^\d]/g, ""), 10);
  if (!Number.isNaN(priceN) && priceN > 0) result.purchase_price_toman = priceN;
  const qtyN = parseInt(String(qtyRaw).replace(/[^\d]/g, ""), 10);
  if (!Number.isNaN(qtyN) && qtyN > 0) result.stock_quantity = qtyN;

  return result;
}
