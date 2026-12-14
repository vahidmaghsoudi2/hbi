# Apply Homepage skin-template unlock + identity cleanup + box-key fix
# Run from repo root:  powershell -ExecutionPolicy Bypass -File scripts/patch-skin-template-unlock.ps1
$ErrorActionPreference = "Stop"
$root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
if (-not (Test-Path (Join-Path $PSScriptRoot "..\frontend\src\pages\ProductIntakePanel.tsx"))) {
  $root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
} else {
  $root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
}
Set-Location $root
$file = "frontend\src\pages\ProductIntakePanel.tsx"
if (-not (Test-Path $file)) { throw "ProductIntakePanel.tsx not found" }
$c = Get-Content $file -Raw -Encoding UTF8

# --- cleanIdentityText helper ---
if ($c -notmatch 'cleanIdentityText') {
  $c = $c.Replace(
    'export function completeFromIntro(raw: string): Draft {',
    @"
/** Strip conversational Persian filler from identity strings (no invented brand/name). */
export function cleanIdentityText(s: string): string {
  return (s || "")
    .replace(/[\u200c\u200b]/g, "")
    .replace(/\b(داریم|دارم|داره|هست|هستند|می‌باشد|مي‌باشد|مي باشد|است|هستم)\b/gi, " ")
    .replace(/\s+/g, " ")
    .trim();
}

export function completeFromIntro(raw: string): Draft {
"@
  )
}

# brand clean
$c = $c.Replace(
  'd.brand = brandMarker[1].trim().replace(/\s+/g, " ");',
  'd.brand = cleanIdentityText(brandMarker[1]).split(/\s+(?:حجم|volume|spf|SPF|فرم|مناسب|ادعای|بازار)\b/i)[0].trim().slice(0, 60);'
)

# name clean
if ($c -notmatch 'if \(d\.brand && name\.includes\(d\.brand\)\)') {
  $c = $c.Replace(
    'let name = (nameBeforeMetadata?.[1] ?? text).trim().replace(/\s+/g, " ").slice(0, 100);',
    "let name = cleanIdentityText(nameBeforeMetadata?.[1] ?? text).replace(/\s+/g, \" \").slice(0, 100);`r`n  if (d.brand && name.includes(d.brand)) {`r`n    name = cleanIdentityText(name.replace(d.brand, \" \")).replace(/\s*برند\s*/gi, \" \").trim();`r`n  }"
  )
}

# hydrator typos
$c = $c.Replace('آبرسان|مرطوب|hydrat|moistur|hyaluron', 'آ\s*برسان|ابرسان|مرطوب|hydrat|moistur|hyaluron')
$c = $c.Replace('آبرسان|مرطوب|hydrat|moistur', 'آ\s*برسان|ابرسان|مرطوب|hydrat|moistur')

# unlock save gate
$oldGate = @"
  const canSaveSkinEvidenceDraft =
    editing &&
    isApprovedSevenProduct &&
    Boolean(draft.product_id.trim()) &&
    draft.product_line === "SKIN" &&
    researchProductId === draft.product_id;
"@
$newGate = @"
  const canSaveSkinEvidenceDraft =
    editing &&
    Boolean(draft.product_id.trim()) &&
    draft.product_line === "SKIN" &&
    Boolean(skinTemplate.trim()) &&
    researchProductId === draft.product_id;
  const canEditSkinBoxes = draft.product_line === "SKIN" && Boolean((skinTemplate || selectedSkinTemplate || "").trim());
"@
if ($c.Contains('isApprovedSevenProduct &&')) {
  $c = $c.Replace($oldGate, $newGate)
}

# UI messages
$c = $c.Replace('این مسیر فقط برای هفت محصول موجودِ ماتریس فعال است.', 'قالب را اپراتور انتخاب می‌کند (یا از تکمیل هوشمند پیشنهاد می‌شود).')
$c = $c.Replace('ثبت باکس‌های این مسیر فعلاً فقط برای هفت شناسهٔ مصوب فعال است.', 'برای محصول جدید ابتدا هویت را ثبت کنید؛ سپس در ویرایش همان Product ID باکس‌ها را با منبع ذخیره کنید. انتخاب قالب از همین حالا آزاد است.')
$c = $c.Replace('ابتدا یکی از هفت محصول مصوب را باز کنید', 'ابتدا محصول پوست را ثبت/باز کنید و قالب را انتخاب کنید')
$c = $c.Replace('ابتدا یک محصول پوستِ موجود را باز کنید', 'ابتدا محصول پوست را ثبت/باز کنید و قالب را انتخاب کنید')
$c = $c.Replace('ثبت باکس‌های ساخت‌یافته فقط برای محصول پوستِ موجود و انتخاب‌شده مجاز است.', 'ثبت باکس‌ها نیازمند ویرایش محصول پوستِ ذخیره‌شده، Product ID، و انتخاب قالب است.')

# enable box editing
$c = $c.Replace('disabled={!canSaveSkinEvidenceDraft}', 'disabled={!canEditSkinBoxes}')
# restore save button gate
$c = $c.Replace(
  'disabled={!canEditSkinBoxes || researchBusy} onClick={() => void saveSkinEvidenceDraft()}',
  'disabled={!canSaveSkinEvidenceDraft || researchBusy} onClick={() => void saveSkinEvidenceDraft()}'
)

# map box keys in runComplete
if ($c -match 'setSkinBoxValues\(boxes\)') {
  $c = $c.Replace(
    'const boxes = suggestSkinBoxValuesFromText(intro, tmpl);',
    "const rawBoxes = suggestSkinBoxValuesFromText(intro, tmpl);`r`n      const mapped: Record<string, string> = {};`r`n      for (const [label, value] of Object.entries(rawBoxes)) {`r`n        if (tmpl === \"HYDRATING_MOISTURIZER\" && label.includes(\"ادعای آبرسانی\")) mapped.claimed_benefits = value;`r`n        else mapped[`template:` + tmpl + `:` + label] = value;`r`n      }"
  )
  $c = $c.Replace('setSkinBoxValues(boxes);', 'setSkinBoxValues(mapped);')
}

# always suggest template (remove SKIN-only guard if present) — leave structure; ensure !isApprovedSevenProduct setSkinTemplate remains

Set-Content -Path $file -Value $c -Encoding UTF8 -NoNewline
Write-Host "Patched $file"
$v = Get-Content $file -Raw
@( 
  "cleanIdentityText: $($v -match 'cleanIdentityText')",
  "canEditSkinBoxes: $($v -match 'canEditSkinBoxes')",
  "seven gate removed from canSave: $(-not ($v -match 'canSaveSkinEvidenceDraft =[\s\S]{0,120}isApprovedSevenProduct'))",
  "mapped boxes: $($v -match 'setSkinBoxValues\(mapped\)')"
) | ForEach-Object { Write-Host $_ }
