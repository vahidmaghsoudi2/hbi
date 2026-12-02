# Product Taxonomy V1 — Operational Classification for Gallery Intake

**Status:** APPROVED working baseline (2026-11-28)  
**Authority:** Product Owner direction + Homepage manager execution  
**Canonical location:** `docs/homepage/product-management/PRODUCT_TAXONOMY_V1.md`  
**Related:** [SKIN_INTAKE_TEMPLATE_FORMS_V1.md](./SKIN_INTAKE_TEMPLATE_FORMS_V1.md), [product-management README](./README.md), Issue #406

## 1. Purpose

Define a single, extensible operational taxonomy so the full gallery catalog can be entered intelligently without forcing a redesign every few days.

This taxonomy is for **Product Master / intake / inventory / reporting**.
Customer-facing store navigation, smart collections, and marketing filters are a **separate display layer** and must not be mixed into Product Master identity rules.

## 2. Design principles (mandatory for implementation)

1. **Data-driven, not hard-coded**  
   Level-1 lines and Level-2 templates must live in a single configuration source (constants module, JSON, or DB lookup table). UI and validation must read from that source. Adding/renaming/removing a category must not require hunting through many files.

2. **Shallow hierarchy**  
   Only two operational levels: `product_line` → `template` (category).  
   Form, shade, finish, volume, fantasy color, solid/liquid, etc. are **attributes**, not new menu levels.

3. **Operator-selected, never silently inferred**  
   `product_line` and `template` are chosen by the operator (or by an explicit, reviewable smart-suggest step). Smart-fill may propose; it must not auto-commit classification.

4. **Backward compatible with current Skin V1**  
   Existing nine skin templates remain valid under `SKIN`. No breaking rename without migration plan.

5. **Easy future edit**  
   - New template under an existing line = config change + optional intake boxes.  
   - New line = config change + minimal UI wiring.  
   - Deprecated template = mark inactive in config; do not delete historical products.

6. **Separation of concerns**  
   - Product Master taxonomy ≠ physical stock movement.  
   - Product Master taxonomy ≠ ecommerce navigation tree.  
   - Evidence / QA rules remain independent of menu labels.

## 3. Level 1 — product_line

| Code | Label (FA) | Notes |
|------|------------|--------|
| `SKIN` | مراقبت پوست | Existing; keeps Skin Template V1 |
| `HAIR` | مراقبت مو | |
| `BEAUTY` | آرایشی | Combines face + lip/nail makeup |
| `FRAGRANCE` | عطر و رایحه | |
| `BODY` | مراقبت بدن | |
| `TOOLS` | ابزار و لوازم جانبی | Non-electrical tools |
| `ELECTRICAL` | برقی | Separated for stock/warranty behavior |
| `ACCESSORIES` | پوشاک و اکسسوری | Socks, costume jewelry, hair accessories |
| `OTHER` | متفرقه | Explicit escape hatch |

Implementation note: extend the existing `PRODUCT_LINE_OPTIONS` (or successor config) from these codes. Do not scatter string literals.

## 4. Level 2 — templates by line

### 4.1 SKIN (aligned with existing Skin Intake V1)

| Code | Label (FA) |
|------|------------|
| `CLEANSING` | شست‌وشو و پاک‌کننده |
| `HYDRATING_MOISTURIZER` | آبرسان و مرطوب‌کننده |
| `SUNSCREEN` | ضدآفتاب |
| `ANTI_ACNE` | ضدجوش و آکنه |
| `BRIGHTENING_SPOT` | روشن‌کننده و ضدلک |
| `SERUM_TREATMENT` | سرم و تقویت‌کننده |
| `TONER` | تونر |
| `MASK_SCRUB` | ماسک و اسکراب |
| `REPAIR_SPECIALTY` | ترمیم و مراقبت تخصصی |
| `OTHER_SKIN` | سایر (پوست) |

Compatibility: map existing codes where possible (`CLEANSING_GEL` / `MICELLAR` → under `CLEANSING` or keep legacy codes active until migration). Prefer additive migration over breaking renames.

### 4.2 HAIR

| Code | Label (FA) |
|------|------------|
| `SHAMPOO_CONDITIONER` | شامپو و نرم‌کننده |
| `HAIR_MASK_REPAIR` | ماسک و ترمیم مو |
| `STYLING` | حالت‌دهنده و تثبیت |
| `HAIR_OIL_SERUM` | روغن و سرم مو |
| `HAIR_COLOR` | رنگ مو |
| `OTHER_HAIR` | سایر (مو) |

Attribute (not template): fantasy vs regular color, permanent/semi/temporary.

### 4.3 BEAUTY

| Code | Label (FA) |
|------|------------|
| `FACE_BASE` | پوست و کرم‌پودر |
| `BLUSH_HIGHLIGHTER` | رژگونه و هایلایتر |
| `EYE_MAKEUP` | آرایش چشم |
| `LIP` | رژ لب و مراقبت لب |
| `NAIL` | لاک و مراقبت ناخن |
| `PRIMER_FIX` | پرایمر و فیکس |
| `BEAUTY_TOOLS` | ابزار آرایش |
| `OTHER_BEAUTY` | سایر (آرایشی) |

Attributes: form (solid/liquid/pencil/palette), shade, finish, coverage.

### 4.4 FRAGRANCE

| Code | Label (FA) |
|------|------------|
| `PERFUME_COLOGNE` | عطر و ادکلن |
| `ESSENCE_OIL` | اسانس و رایحه |
| `BODY_FABRIC_SPRAY` | اسپری بدن و لباس |
| `MINI_SET` | مینی‌سایز و ست |
| `OTHER_FRAGRANCE` | سایر |

### 4.5 BODY

| Code | Label (FA) |
|------|------------|
| `BODY_MOISTURIZER` | آبرسان و مرطوب‌کننده بدن |
| `BODY_SCRUB` | اسکراب و لایه‌بردار بدن |
| `BODY_MASK` | ماسک بدن |
| `DEODORANT` | ضدتعریق و خوشبوکننده |
| `HAND_FOOT` | مراقبت دست و پا |
| `OTHER_BODY` | سایر (بدن) |

### 4.6 TOOLS

| Code | Label (FA) |
|------|------------|
| `HAIR_TOOL` | ابزار مو |
| `NAIL_TOOL` | ابزار ناخن |
| `PAD_WIPE` | پد و دستمال |
| `BAG_MIRROR` | کیف و آینه |
| `OTHER_TOOL` | سایر ابزار |

### 4.7 ELECTRICAL

| Code | Label (FA) |
|------|------------|
| `HAIR_ELECTRICAL` | سشوار / اتو مو / برقی مو |
| `OTHER_ELECTRICAL` | سایر برقی |

### 4.8 ACCESSORIES

| Code | Label (FA) |
|------|------------|
| `SOCKS` | جوراب |
| `FASHION_JEWELRY` | بدلیجات |
| `HAIR_ACCESSORY` | اکسسوری مو |
| `OTHER_ACCESSORY` | سایر |

### 4.9 OTHER

| Code | Label (FA) |
|------|------------|
| `OTHER_GENERAL` | متفرقه |

## 5. Attributes (not categories)

Use attributes for variation. Do not create new templates for these:

- Product form (cream, gel, liquid, solid, pencil, palette, spray, …)
- Shade / color code / undertone / finish / coverage
- Volume / size
- Hair type / skin type / concern (as tags or structured fields when authorized)
- Fragrance family
- Fantasy / permanent / semi-permanent (hair color)
- SPF, water resistance (where relevant)
- Brand family

## 6. Deferred (explicitly out of this baseline)

- Smart collections (best-sellers, under price X, gift sets as navigation)
- Full ecommerce filter UI and marketing tags
- Deep 3+ level menu trees inside Product Master
- Auto-inference of line/template from free text without operator confirmation

These may be added later as a **display/navigation layer** driven by the same taxonomy + attributes.

## 7. Implementation contract (for developers / agents)

1. Single source of truth for lines + templates (e.g. `productTaxonomy.ts` or equivalent).
2. Intake UI loads templates by selected `product_line` from that source.
3. Validation rejects unknown line/template codes unless marked active in config.
4. Historical products keep their stored codes even if a template is later deactivated.
5. Skin-specific evidence boxes remain governed by Skin Intake V1; other lines may start with shared identity + free extras until their box sets are approved.
6. No schema/API expansion is authorized by this document alone beyond storing `product_line` + template code already compatible with current patterns.

## 8. Change process

- Small edit (label, add template under existing line): update this file + config source; PR.
- New product_line: update this file + config + minimal UI; PO note in Issue #406 if policy-level.
- Breaking rename/removal: migration plan required; do not silent-rewrite stored products.

## 9. Handoff

This taxonomy is the working baseline for bulk intelligent gallery intake.  
Next executable steps:
1. Encode Level-1 / Level-2 in a single frontend config module.
2. Wire intake UI to load templates by line.
3. Keep Skin V1 boxes; add minimal shared boxes for other lines as needed.
4. Do not block purchase/stock flows on incomplete attribute richness.
