/**
 * Product Taxonomy V1 — single source of truth for operational classification.
 * Canonical policy: docs/homepage/product-management/PRODUCT_TAXONOMY_V1.md
 *
 * Rules:
 * - Operator selects product_line and template; never silently infer.
 * - Add/rename/deactivate here; do not scatter string literals in UI.
 * - Historical products keep stored codes even if a template is later deactivated.
 */

export type ProductLineCode =
  | "SKIN"
  | "HAIR"
  | "BEAUTY"
  | "FRAGRANCE"
  | "BODY"
  | "TOOLS"
  | "ELECTRICAL"
  | "ACCESSORIES"
  | "OTHER";

export type TaxonomyTemplate = {
  code: string;
  labelFa: string;
  /** When false, hidden from new intake but still valid for existing products */
  active?: boolean;
};

export type ProductLineDef = {
  code: ProductLineCode;
  labelFa: string;
  labelEn: string;
  templates: readonly TaxonomyTemplate[];
};

/** Level-1 lines + Level-2 templates. Edit this object to change taxonomy. */
export const PRODUCT_TAXONOMY: readonly ProductLineDef[] = [
  {
    code: "SKIN",
    labelFa: "مراقبت پوست",
    labelEn: "SKIN",
    templates: [
      // Legacy Skin V1 codes kept active for compatibility with existing intake boxes
      { code: "HYDRATING_MOISTURIZER", labelFa: "آبرسان و مرطوب‌کننده" },
      { code: "SUNSCREEN", labelFa: "ضدآفتاب" },
      { code: "BRIGHTENING_SPOT", labelFa: "روشن‌کننده و ضدلک" },
      { code: "MICELLAR", labelFa: "میسلار واتر" },
      { code: "TONER", labelFa: "تونر" },
      { code: "CLEANSING_GEL", labelFa: "ژل شستشو" },
      { code: "ANTI_ACNE", labelFa: "ضدجوش و آکنه" },
      { code: "EXFOLIANT", labelFa: "ماسک و اسکراب / لایه‌بردار" },
      { code: "OTHER_SKIN", labelFa: "سایر (پوست)" },
      // Extended labels from Taxonomy V1 (can be activated when box sets exist)
      { code: "SERUM_TREATMENT", labelFa: "سرم و تقویت‌کننده", active: false },
      { code: "REPAIR_SPECIALTY", labelFa: "ترمیم و مراقبت تخصصی", active: false },
      { code: "CLEANSING", labelFa: "شست‌وشو و پاک‌کننده (تجمیعی)", active: false },
    ],
  },
  {
    code: "HAIR",
    labelFa: "مراقبت مو",
    labelEn: "HAIR",
    templates: [
      { code: "SHAMPOO_CONDITIONER", labelFa: "شامپو و نرم‌کننده" },
      { code: "HAIR_MASK_REPAIR", labelFa: "ماسک و ترمیم مو" },
      { code: "STYLING", labelFa: "حالت‌دهنده و تثبیت" },
      { code: "HAIR_OIL_SERUM", labelFa: "روغن و سرم مو" },
      { code: "HAIR_COLOR", labelFa: "رنگ مو" },
      { code: "OTHER_HAIR", labelFa: "سایر (مو)" },
    ],
  },
  {
    code: "BEAUTY",
    labelFa: "آرایشی",
    labelEn: "BEAUTY",
    templates: [
      { code: "FACE_BASE", labelFa: "پوست و کرم‌پودر" },
      { code: "BLUSH_HIGHLIGHTER", labelFa: "رژگونه و هایلایتر" },
      { code: "EYE_MAKEUP", labelFa: "آرایش چشم" },
      { code: "LIP", labelFa: "رژ لب و مراقبت لب" },
      { code: "NAIL", labelFa: "لاک و مراقبت ناخن" },
      { code: "PRIMER_FIX", labelFa: "پرایمر و فیکس" },
      { code: "BEAUTY_TOOLS", labelFa: "ابزار آرایش" },
      { code: "OTHER_BEAUTY", labelFa: "سایر (آرایشی)" },
    ],
  },
  {
    code: "FRAGRANCE",
    labelFa: "عطر و رایحه",
    labelEn: "FRAGRANCE",
    templates: [
      { code: "PERFUME_COLOGNE", labelFa: "عطر و ادکلن" },
      { code: "ESSENCE_OIL", labelFa: "اسانس و رایحه" },
      { code: "BODY_FABRIC_SPRAY", labelFa: "اسپری بدن و لباس" },
      { code: "MINI_SET", labelFa: "مینی‌سایز و ست" },
      { code: "OTHER_FRAGRANCE", labelFa: "سایر (عطر)" },
    ],
  },
  {
    code: "BODY",
    labelFa: "مراقبت بدن",
    labelEn: "BODY",
    templates: [
      { code: "BODY_MOISTURIZER", labelFa: "آبرسان و مرطوب‌کننده بدن" },
      { code: "BODY_SCRUB", labelFa: "اسکراب و لایه‌بردار بدن" },
      { code: "BODY_MASK", labelFa: "ماسک بدن" },
      { code: "DEODORANT", labelFa: "ضدتعریق و خوشبوکننده" },
      { code: "HAND_FOOT", labelFa: "مراقبت دست و پا" },
      { code: "OTHER_BODY", labelFa: "سایر (بدن)" },
    ],
  },
  {
    code: "TOOLS",
    labelFa: "ابزار و لوازم جانبی",
    labelEn: "TOOLS",
    templates: [
      { code: "HAIR_TOOL", labelFa: "ابزار مو" },
      { code: "NAIL_TOOL", labelFa: "ابزار ناخن" },
      { code: "PAD_WIPE", labelFa: "پد و دستمال" },
      { code: "BAG_MIRROR", labelFa: "کیف و آینه" },
      { code: "OTHER_TOOL", labelFa: "سایر ابزار" },
    ],
  },
  {
    code: "ELECTRICAL",
    labelFa: "برقی",
    labelEn: "ELECTRICAL",
    templates: [
      { code: "HAIR_ELECTRICAL", labelFa: "سشوار / اتو مو / برقی مو" },
      { code: "OTHER_ELECTRICAL", labelFa: "سایر برقی" },
    ],
  },
  {
    code: "ACCESSORIES",
    labelFa: "پوشاک و اکسسوری",
    labelEn: "ACCESSORIES",
    templates: [
      { code: "SOCKS", labelFa: "جوراب" },
      { code: "FASHION_JEWELRY", labelFa: "بدلیجات" },
      { code: "HAIR_ACCESSORY", labelFa: "اکسسوری مو" },
      { code: "OTHER_ACCESSORY", labelFa: "سایر" },
    ],
  },
  {
    code: "OTHER",
    labelFa: "متفرقه",
    labelEn: "OTHER",
    templates: [{ code: "OTHER_GENERAL", labelFa: "متفرقه" }],
  },
] as const;

/** Active product lines for dropdowns (intake / filters). */
export function getProductLineOptions(): { value: ProductLineCode; label: string }[] {
  return PRODUCT_TAXONOMY.map((line) => ({
    value: line.code,
    label: `${line.labelFa} (${line.labelEn})`,
  }));
}

/** Active templates for a line (new intake). Inactive templates excluded. */
export function getTemplatesForLine(line: string | null | undefined): TaxonomyTemplate[] {
  const code = (line ?? "").trim().toUpperCase();
  const def = PRODUCT_TAXONOMY.find((l) => l.code === code);
  if (!def) return [];
  return def.templates.filter((t) => t.active !== false);
}

/** Any template including inactive (for edit of historical products). */
export function getAllTemplatesForLine(line: string | null | undefined): TaxonomyTemplate[] {
  const code = (line ?? "").trim().toUpperCase();
  const def = PRODUCT_TAXONOMY.find((l) => l.code === code);
  return def ? [...def.templates] : [];
}

export function isKnownProductLine(line: string | null | undefined): boolean {
  const code = (line ?? "").trim().toUpperCase();
  return PRODUCT_TAXONOMY.some((l) => l.code === code);
}

export function isKnownTemplate(line: string | null | undefined, template: string | null | undefined): boolean {
  const t = (template ?? "").trim().toUpperCase();
  if (!t) return false;
  return getAllTemplatesForLine(line).some((x) => x.code.toUpperCase() === t);
}
