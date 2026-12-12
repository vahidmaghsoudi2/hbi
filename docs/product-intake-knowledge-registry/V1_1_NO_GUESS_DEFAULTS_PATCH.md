# V1.1 No-Guess Defaults — Surgical Patch Specification

**Branch:** `agent/grok/homepage-v1.1-alignment-no-guess-smart-complete/20261212`  
**Target file:** `frontend/src/pages/ProductIntakePanel.tsx`  
**Base SHA (master):** `17f09928bc4d66c0f96b0958271ff54d0aa183a9`

## Why this change (Value / Risk)

**Value-add**
- Prevents silent invention of product identity (variant, size, brand).
- Makes DuplicateCheck fingerprint honest.
- Implements the core V1.1 rule: «هیچ داده‌ای از روی حدس ساخته نمی‌شود».

**Risk if left unchanged**
- Wrong Product Master records enter the system.
- Downstream stock, recommendation and QA inherit polluted identity.
- Future data-cleanup cost rises sharply.

## Exact changes (3 locations only)

### 1. EMPTY constant

**Replace:**
```ts
const EMPTY: Draft = {
  product_id: "",
  brand: "",
  product_name: "",
  product_line: "",
  variant: "clear",
  size_value: 50,
  size_unit: "ml",
  spf: "",
  category: "",
  barcode_gtin: "",
  packaging_version: "",
  identity_status: "NEEDS_REVIEW",
  qa_verdict: "PENDING",
  status: "DRAFT",
};
```

**With:**
```ts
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
```

### 2. Brand extraction inside completeFromIntro

**Remove** the hard-coded brand invention chain:
```ts
} else if (/پرودرما|proderma/i.test(text)) d.brand = "Proderma";
else if (/ایزدین|isdin/i.test(text)) d.brand = "ISDIN";
// ... all similar hard-coded brands
```

**Keep only:**
```ts
// V1.1 no-guess: brand only from explicit marker or strong Latin proper-name pattern.
// Hard-coded brand lists removed — they invent identity without operator confirmation.
const brandMarker = text.match(/(?:برند|brand)\s*[:：-]?\s*([^،,;؛|]+?)(?=\s*(?:[،,;؛|]|\b(?:حجم|volume|spf|SPF)\b)|$)/i);
if (brandMarker?.[1]?.trim()) {
  d.brand = brandMarker[1].trim().replace(/\s+/g, " ");
} else {
  const latin = text.match(/\b([A-Z][A-Za-z0-9\-']{1,28}(?:\s+[A-Z][A-Za-z0-9\-']{1,28}){0,3})\b/);
  d.brand = latin ? latin[1].trim() : "";
}
```

### 3. fromProduct defaults

**Replace:**
```ts
variant: String(p.variant ?? "clear"),
size_value: Number(p.size_value ?? 50),
size_unit: String(p.size_unit ?? "ml"),
```

**With:**
```ts
variant: String(p.variant ?? ""),
size_value: Number(p.size_value ?? 0),
size_unit: String(p.size_unit ?? ""),
```

## Non-goals
- No new templates
- No SERUM_TREATMENT
- No schema / API / lifecycle change
- No automatic activation
- Category suggestion remains suggestion only (never becomes Product Line)

## Current branch status note
The ProductIntakePanel.tsx on this branch was temporarily truncated by a tool size limit during automated write.  
**Do not merge until the three changes above are applied on top of the clean master version of the file.**

Recommended next step for operator/PO:
1. Checkout this branch.
2. Reset `frontend/src/pages/ProductIntakePanel.tsx` to master content.
3. Apply the three surgical replacements above.
4. Run existing unit/browser tests related to intake.
5. Open PR only after green CI.
