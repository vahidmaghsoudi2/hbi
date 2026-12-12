import { useEffect, useState } from "react";
import {
  checkDuplicate,
  createProduct,
  createResearchDraft,
  getProductEvidence,
  verifyEvidence,
  recordDuplicateDecision,
  updateProduct,
} from "../api/client";
import type {
  DuplicateCheckResponse,
  EvidenceDTO,
  ProductCreateRequest,
  ProductDTO,
  ProductUpdateRequest,
} from "../types/api";

type Props = {
  token?: string | null;
  onEnsureSession?: () => Promise<string | null>;
  onRegistered?: (productId: string) => void;
  editProduct?: ProductDTO | null;
  onCancelEdit?: () => void;
};

/** Product Line V1 — operator classification only; never inferred from text/category/AI. */
const PRODUCT_LINE_OPTIONS = [
  { value: "SKIN", label: "پوست (SKIN)" },
  { value: "HAIR", label: "مو (HAIR)" },
  { value: "BEAUTY", label: "زیبایی (BEAUTY)" },
  { value: "TOOLS", label: "ابزار (TOOLS)" },
  { value: "OTHER", label: "متفرقه (OTHER)" },
] as const;

const SKIN_TEMPLATES = [
  ["HYDRATING_MOISTURIZER", "آبرسان / مرطوب‌کننده", ["فرم محصول (سرم / ژل / کرم / لوسیون / امولسیون / نامشخص)", "بافت", "حس پوستی اعلام‌شده", "روز / شب / هر دو طبق منبع", "ادعای آبرسانی یا حفظ رطوبت (متن + منبع)", "مواد جاذب رطوبت اعلام‌شده (مثل هیالورونیک اسید، فقط با منبع)", "مواد نرم‌کننده اعلام‌شده (فقط با منبع)", "مواد کاهنده تبخیر آب اعلام‌شده (فقط با منبع)", "نقش ترکیبات در حفظ رطوبت (تفسیر علمی با منبع مستقل)", "فهرست INCI کامل یا جزئی و نسخه/بازار", "عطر / الکل طبق INCI همین نسخه"]],
  ["SUNSCREEN", "ضدآفتاب", ["SPF", "PA / ادعای UVA", "نوع فیلتر", "مقاومت در برابر آب", "رنگی / بی‌رنگ", "صورت / بدن"]],
  ["BRIGHTENING_SPOT", "روشن‌کننده / ضدلک", ["هدف اعلام‌شده", "مواد فعال اعلام‌شده", "بازه زمانی ادعای سازنده", "اعداد ادعای سازنده (فقط با منبع)"]],
  ["MICELLAR", "میسلار واتر", ["پاک‌کنندگی آرایش", "نیاز به آبکشی", "مناسب اطراف چشم طبق برچسب"]],
  ["TONER", "تونر", ["نقش اعلام‌شده", "الکل طبق فرمول اعلام‌شده"]],
  ["CLEANSING_GEL", "ژل شستشو", ["آبکشی‌شونده", "تمرکز اعلام‌شده", "تناوب مصرف طبق برچسب"]],
  ["ANTI_ACNE", "ضدجوش", ["تمرکز اعلام‌شده", "مواد فعال اعلام‌شده", "ماندگار / آبکشی"]],
  ["EXFOLIANT", "لایه‌بردار", ["نوع لایه‌بردار", "اسیدها یا ذرات اعلام‌شده", "تناوب مصرف", "هشدار تحریک از برچسب"]],
  ["OTHER_SKIN", "سایر (پوست)", ["چرا در قالب‌های بالا جا نگرفت", "یادداشت ساخت‌یافته اپراتور"]],
] as const;

/** Seven approved existing dossiers only; template is tied to Product Master identity. */
const SKIN_SEVEN_PRODUCT_TEMPLATES: Record<string, string> = {
  "HBI-PROD-FE320FA135B843B6": "OTHER_SKIN",
  "HBI-PROD-2CC249240D504453": "CLEANSING_GEL",
  "HBI-PROD-C29AA2F410A84CCA": "CLEANSING_GEL",
  "HBI-PROD-7F55ED88F41144F1": "SUNSCREEN",
  "HBI-PROD-96788ADC488942E3": "SUNSCREEN",
  "HBI-PROD-70EEE418BE0F4DAB": "BRIGHTENING_SPOT",
  "HBI-PROD-22C55A8223A945A6": "HYDRATING_MOISTURIZER",
};

const SKIN_PRODUCT_SPECIFIC_BOXES: Record<string, readonly string[]> = {
  "HBI-PROD-FE320FA135B843B6": ["پپتیدها و ترکیبات کلیدی طبق منبع", "ادعاهای اختصاصی بوستر طبق منبع"],
  "HBI-PROD-2CC249240D504453": ["سالیسیلیک اسید و غلظتِ اعلام‌شده در همین نسخه", "بازار و نسخهٔ منبع Neutrogena"],
  "HBI-PROD-C29AA2F410A84CCA": ["مشتق ویتامین C طبق INCI همین نسخه", "غلظت مادهٔ شاخص، فقط اگر منبع اعلام کرده باشد"],
  "HBI-PROD-7F55ED88F41144F1": ["درجه‌بندی PA/UVA همین نسخه", "فیلترهای UV همین نسخه/بازار", "مقاومت در برابر آب، فقط اگر برچسب تصریح کند"],
  "HBI-PROD-96788ADC488942E3": ["فیلترهای UV همین نسخه/بازار", "ادعای ضدلک و نقطهٔ پایانیِ اعلام‌شده"],
  "HBI-PROD-70EEE418BE0F4DAB": ["نتیجهٔ آزمون بالینی و مدت آن", "نتیجهٔ آزمون مصرف‌کننده، حجم نمونه و مدت آن"],
  "HBI-PROD-22C55A8223A945A6": ["درصد آزلائیک اسیدِ اعلام‌شده در منبع", "ترکیبات پشتیبانِ اعلام‌شده طبق منبع", "ادعای تسکینِ اعلام‌شده طبق منبع"],
};

function skinProductEvidenceField(productId: string, label: string): string | undefined {
  if (label.includes("بازار و نسخهٔ منبع")) return "other_attributes";
  if (label.includes("درجه‌بندی PA/UVA")) return "other_attributes";
  if (label.includes("مقاومت در برابر آب")) return "manufacturer_claims";
  if (label.includes("ادعا") || label.includes("نتیجهٔ آزمون")) return "manufacturer_claims";
  if (
    label.includes("ترکیبات") ||
    label.includes("فیلترهای UV") ||
    label.includes("پپتیدها") ||
    label.includes("مشتق ویتامین C") ||
    label.includes("آزلائیک اسید") ||
    label.includes("سالیسیلیک اسید")
  ) return "ingredients";
  return undefined;
}

/** Map only to existing ProductKnowledge fields; unclassified details use other_attributes. */
function skinTemplateEvidenceField(template: string, label: string): string | undefined {
  if (template === "HYDRATING_MOISTURIZER") {
    if (label.includes("فرم محصول") || label === "بافت") return "other_attributes";
    if (label === "حس پوستی اعلام‌شده") return "manufacturer_claims";
    if (label.includes("روز / شب")) return "usage_instructions";
    if (label.includes("ادعای آبرسانی")) return "claimed_benefits";
    if (label.includes("نقش ترکیبات")) return "ingredient_roles";
    if (
      label.includes("مواد جاذب رطوبت") ||
      label.includes("مواد نرم‌کننده") ||
      label.includes("مواد کاهنده تبخیر آب") ||
      label.includes("فهرست INCI") ||
      label.includes("عطر / الکل")
    ) return "ingredients";
  }
  if (template === "BRIGHTENING_SPOT") {
    if (label === "هدف اعلام‌شده") return "known_use_cases";
    if (label === "مواد فعال اعلام‌شده") return "ingredients";
    if (label.includes("بازه زمانی") || label.includes("اعداد ادعای")) return "manufacturer_claims";
  }
  if (template === "CLEANSING_GEL") {
    if (label === "آبکشی‌شونده" || label.includes("تناوب مصرف")) return "usage_instructions";
    if (label === "تمرکز اعلام‌شده") return "known_use_cases";
  }
  if (template === "SUNSCREEN") {
    if (label === "SPF" || label.includes("PA / ادعای UVA") || label === "رنگی / بی‌رنگ") return "other_attributes";
    if (label === "نوع فیلتر") return "ingredients";
    if (label === "مقاومت در برابر آب") return "manufacturer_claims";
    if (label === "صورت / بدن") return "known_use_cases";
  }
  if (template === "MICELLAR") {
    if (label === "پاک‌کنندگی آرایش" || label === "مناسب اطراف چشم طبق برچسب") return "known_use_cases";
    if (label === "نیاز به آبکشی") return "usage_instructions";
  }
  if (template === "TONER") {
    if (label === "نقش اعلام‌شده") return "known_use_cases";
    if (label === "الکل طبق فرمول اعلام‌شده") return "ingredients";
  }
  if (template === "ANTI_ACNE") {
    if (label === "تمرکز اعلام‌شده") return "known_use_cases";
    if (label === "مواد فعال اعلام‌شده") return "ingredients";
    if (label === "ماندگار / آبکشی") return "usage_instructions";
  }
  if (template === "EXFOLIANT") {
    if (label === "نوع لایه‌بردار" || label === "اسیدها یا ذرات اعلام‌شده") return "ingredients";
    if (label === "تناوب مصرف") return "usage_instructions";
    if (label === "هشدار تحریک از برچسب") return "contraindications";
  }
  if (template === "OTHER_SKIN") return "other_attributes";
  return undefined;
}

/** Existing ProductKnowledge fields with an exact V1 persistence destination. */
const SKIN_OK_EVIDENCE_FIELDS = [
  { key: "skin_goals", label: "کاربردهای پوستی اعلام‌شده سازنده", field: "known_use_cases" },
  { key: "warnings", label: "موارد منع مصرف صریح طبق منبع", field: "contraindications" },
  { key: "usage", label: "روش مصرف طبق منبع", field: "usage_instructions" },
  { key: "ingredients", label: "ترکیبات کلیدی اعلام‌شده", field: "ingredients" },
  { key: "ingredient_roles", label: "نقش ترکیبات (JSON یا نام:ROLE؛ CORE/SUPPORT/CLAIM-LINK/RISK/TECH/UNKNOWN)", field: "ingredient_roles" },
] as const;

type Draft = {
  product_id: string;
  brand: string;
  product_name: string;
  product_line: string;
  variant: string;
  size_value: number;
  size_unit: string;
  spf: string;
  category: string;
  barcode_gtin: string;
  packaging_version: string;
  identity_status: string;
  qa_verdict: string;
  status: string;
};

const EMPTY: Draft = {
  product_id: "",
  brand: "",
  product_name: "",
  product_line: "",
  // V1.1 no-guess: never invent identity defaults. Operator must supply real values.
  variant: "",
  size_value: 0,
  size_unit: "",
  spf: "",
  category: "",
  barcode_gtin: "",
  packaging_version: "",
  identity_status: "NEEDS_REVIEW",
  qa_verdict: "PENDING",
  status: "DRAFT",
};

/** Normalize for compare / API (trim + upper). Empty stays empty. */
export function normalizeProductLine(value: string | null | undefined): string {
  return (value ?? "").trim().toUpperCase();
}

/**
 * Option-2 semantic: include product_line in PATCH only when the operator
 * actually changed it relative to the value loaded at Edit start.
 */
export function productLineForPatch(
  initialLine: string | null | undefined,
  currentLine: string | null | undefined,
): string | undefined {
  const initial = normalizeProductLine(initialLine);
  const current = normalizeProductLine(currentLine);
  if (current === initial) return undefined;
  if (!current) return undefined;
  return current;
}

/** Identity fields bound to DuplicateCheck input_snapshot (backend WP-01). */
export type IdentitySnapshot = {
  product_id: string;
  brand: string;
  product_name: string;
  variant: string;
  size_value: number | null;
  size_unit: string;
  barcode_gtin: string;
  packaging_version: string;
};

export function buildIdentitySnapshot(d: {
  product_id: string;
  brand: string;
  product_name: string;
  variant: string;
  size_value: number;
  size_unit: string;
  barcode_gtin: string;
  packaging_version: string;
}): IdentitySnapshot {
  return {
    product_id: d.product_id.trim(),
    brand: d.brand.trim(),
    product_name: d.product_name.trim(),
    variant: (d.variant || "").trim(),
    size_value: Number.isFinite(d.size_value) ? d.size_value : null,
    size_unit: (d.size_unit || "").trim(),
    barcode_gtin: (d.barcode_gtin || "").trim(),
    packaging_version: (d.packaging_version || "").trim(),
  };
}

/** Stable fingerprint; any change invalidates prior check/decision. */
export function identityFingerprint(s: IdentitySnapshot): string {
  return JSON.stringify({
    product_id: s.product_id.toLowerCase(),
    brand: s.brand.toLowerCase(),
    product_name: s.product_name.toLowerCase(),
    variant: s.variant.toLowerCase(),
    size_value: s.size_value,
    size_unit: s.size_unit.toLowerCase(),
    barcode_gtin: s.barcode_gtin.toLowerCase(),
    packaging_version: s.packaging_version.toLowerCase(),
  });
}

/**
 * Gate: may the operator proceed to create after a DuplicateCheck result?
 * Pure helper for UI + unit verification without browser harness.
 */
export function canCreateAfterDuplicateCheck(args: {
  check: DuplicateCheckResponse | null;
  checkFingerprint: string | null;
  currentFingerprint: string;
  recordedDecision: string | null;
}): { ok: boolean; reason: string } {
  const { check, checkFingerprint, currentFingerprint, recordedDecision } = args;
  if (!check || !check.check_id) {
    return { ok: false, reason: "DUPLICATE_CHECK_REQUIRED" };
  }
  if (!checkFingerprint || checkFingerprint !== currentFingerprint) {
    return { ok: false, reason: "IDENTITY_CHANGED_RECHECK_REQUIRED" };
  }
  const result = String(check.result || "").toUpperCase();
  if (result === "EXISTING") {
    return { ok: false, reason: "EXISTING_BLOCKED" };
  }
  if (result === "NEW") {
    return { ok: true, reason: "NEW" };
  }
  if (result === "POSSIBLE_MATCH") {
    if (String(recordedDecision || "").toUpperCase() === "NEW") {
      return { ok: true, reason: "POSSIBLE_MATCH_NEW_DECISION" };
    }
    return { ok: false, reason: "OPERATOR_DECISION_REQUIRED" };
  }
  return { ok: false, reason: "UNKNOWN_CHECK_RESULT" };
}

/** Complete protocol fields from intro text — extract only, no invented medical claims. */
export function completeFromIntro(raw: string): Draft {
  const text = raw.trim();
  const d: Draft = { ...EMPTY };

  const spfM = text.match(/SPF\s*(\d+\+?)/i);
  d.spf = spfM ? `SPF ${spfM[1]}` : "";

  const sizeM = text.match(/(\d+(?:\.\d+)?)\s*(ml|میلی[\s‌]*لیتر|میلیلیتر|گرم|g\b)/i);
  if (sizeM) {
    d.size_value = parseFloat(sizeM[1]);
    d.size_unit = /گرم|\bg\b/i.test(sizeM[2]) ? "g" : "ml";
  }

  if (/رنگی|tint|color/i.test(text)) d.variant = "tinted";
  else if (/بی\s*رنگ|بدون\s*رنگ|clear|بی‌رنگ/i.test(text)) d.variant = "clear";

  // V1.1 no-guess: brand only from explicit marker or strong Latin proper-name pattern.
  // Hard-coded brand lists removed — they invent identity without operator confirmation.
  const brandMarker = text.match(/(?:برند|brand)\s*[:：-]?\s*([^،,;؛|]+?)(?=\s*(?:[،,;؛|]|\b(?:حجم|volume|spf|SPF)\b)|$)/i);
  if (brandMarker?.[1]?.trim()) {
    d.brand = brandMarker[1].trim().replace(/\s+/g, " ");
  } else {
    const latin = text.match(/\b([A-Z][A-Za-z0-9\-']{1,28}(?:\s+[A-Z][A-Za-z0-9\-']{1,28}){0,3})\b/);
    d.brand = latin ? latin[1].trim() : "";
  }

  if (/ضد\s*آفتاب|ضدآفتاب|sunscreen|spf/i.test(text)) {
    if (/لک|unify|spot|lightening|روشن/i.test(text)) d.category = "ضدآفتاب ضدلک صورت";
    else if (/رنگی|tint/i.test(text)) d.category = "ضدآفتاب رنگی صورت";
    else d.category = "ضدآفتاب صورت";
  } else if (/آبرسان|مرطوب|hydrat|moistur/i.test(text)) d.category = "مرطوب‌کننده / آبرسان";
  else if (/ضدچروک|anti.?age/i.test(text)) d.category = "ضدپیری صورت";
  else d.category = "مراقبت پوست";

  const nameBeforeMetadata = text.match(/^(.*?)(?=\s*(?:،|,)\s*(?:برند|brand)\b|\s+(?:حجم|volume)\s+\d|\s+(?:SPF)\s*\d+\+?\s*(?:حجم|volume)\b)/i);
  let name = (nameBeforeMetadata?.[1] ?? text).trim().replace(/\s+/g, " ").slice(0, 100);
  if (d.spf && !/SPF/i.test(name)) name = name + " (" + d.spf + ")";
  d.product_name = name;

  // product_id is allocated by the backend after DuplicateCheck; never invent one here.
  d.product_id = "";

  d.identity_status = "NEEDS_REVIEW";
  d.qa_verdict = "PENDING";
  d.status = "DRAFT";
  // product_line intentionally left empty — operator must select explicitly
  d.product_line = "";
  return d;
}

function fromProduct(p: ProductDTO): Draft {
  const lineRaw = (p as { product_line?: string | null }).product_line;
  return {
    product_id: p.product_id,
    brand: p.brand || "",
    product_name: p.product_name || "",
    product_line: typeof lineRaw === "string" ? lineRaw : "",
    variant: String(p.variant ?? ""),
    size_value: Number(p.size_value ?? 0),
    size_unit: String(p.size_unit ?? ""),
    spf: "",
    category: "",
    barcode_gtin: String((p as { barcode_gtin?: string | null }).barcode_gtin ?? ""),
    packaging_version: String((p as { packaging_version?: string | null }).packaging_version ?? ""),
    identity_status: String(p.identity_status ?? "NEEDS_REVIEW"),
    qa_verdict: String((p as { qa_verdict?: string | null }).qa_verdict ?? "PENDING"),
    status: String(p.status ?? "DRAFT"),
  };
}
