$ErrorActionPreference = "Stop"
$root = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $root
$file = "frontend\src\pages\ProductIntakePanel.tsx"
if (-not (Test-Path $file)) { throw "Missing $file" }
$c = Get-Content $file -Raw -Encoding UTF8

function Ensure-CleanIdentity([string]$text) {
  if ($text -match 'function cleanIdentityText') { return $text }
  return $text.Replace(
    'export function completeFromIntro(raw: string): Draft {',
@"
export function cleanIdentityText(s: string): string {
  return (s || "")
    .replace(/[\u200c\u200b]/g, "")
    .replace(/\b(داریم|دارم|داره|هست|هستند|می‌باشد|مي‌باشد|مي باشد|است|هستم)\b/gi, " ")
    .replace(/\s+/g, " ")
    .trim();
}

export function completeFromIntro(raw: string): Draft {
"@)
}

$c = Ensure-CleanIdentity $c
$c = $c.Replace('d.brand = brandMarker[1].trim().replace(/\s+/g, " ");','d.brand = cleanIdentityText(brandMarker[1]).split(/\s+(?:حجم|volume|spf|SPF|فرم|مناسب|ادعای|بازار)\b/i)[0].trim().slice(0, 60);')

if ($c -notmatch 'if \(d\.brand && name\.includes\(d\.brand\)\)') {
  $c = $c.Replace(
    'let name = (nameBeforeMetadata?.[1] ?? text).trim().replace(/\s+/g, " ").slice(0, 100);',
    "let name = cleanIdentityText(nameBeforeMetadata?.[1] ?? text).replace(/\s+/g, \" \").slice(0, 100);`r`n  if (d.brand && name.includes(d.brand)) {`r`n    name = cleanIdentityText(name.replace(d.brand, \" \")).replace(/\s*برند\s*/gi, \" \").trim();`r`n  }"
  )
}

$c = $c.Replace('آبرسان|مرطوب|hydrat|moistur|hyaluron','آ\s*برسان|ابرسان|مرطوب|hydrat|moistur|hyaluron')
$c = $c.Replace('آبرسان|مرطوب|hydrat|moistur','آ\s*برسان|ابرسان|مرطوب|hydrat|moistur')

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
    Boolean((skinTemplate || selectedSkinTemplate || "").trim()) &&
    researchProductId === draft.product_id;
  const canEditSkinBoxes =
    draft.product_line === "SKIN" && Boolean((skinTemplate || selectedSkinTemplate || "").trim());
"@
if ($c.Contains($oldGate)) { $c = $c.Replace($oldGate, $newGate) }

$c = $c.Replace('این مسیر فقط برای هفت محصول موجودِ ماتریس فعال است.','قالب را اپراتور انتخاب می‌کند یا از تکمیل هوشمند پیشنهاد می‌شود.')
$c = $c.Replace('ثبت باکس‌های این مسیر فعلاً فقط برای هفت شناسهٔ مصوب فعال است.','پس از ثبت هویت و Product ID، در ویرایش می‌توانید باکس‌ها را ذخیره کنید. انتخاب قالب از ابتدا آزاد است.')
$c = $c.Replace('ابتدا یکی از هفت محصول مصوب را باز کنید','ابتدا محصول پوست را ثبت/باز کنید و قالب را انتخاب کنید')
$c = $c.Replace('ابتدا یک محصول پوستِ موجود را باز کنید','ابتدا محصول پوست را ثبت/باز کنید و قالب را انتخاب کنید')

$c = $c.Replace('disabled={!canSaveSkinEvidenceDraft}','disabled={!canEditSkinBoxes}')
$c = $c.Replace('disabled={!canEditSkinBoxes || researchBusy} onClick={() => void saveSkinEvidenceDraft()}','disabled={!canSaveSkinEvidenceDraft || researchBusy} onClick={() => void saveSkinEvidenceDraft()}')

if ($c -match 'setSkinBoxValues\(boxes\)') {
  $c = $c.Replace('const boxes = suggestSkinBoxValuesFromText(intro, tmpl);', @"
const rawBoxes = suggestSkinBoxValuesFromText(intro, tmpl);
      const mapped: Record<string, string> = {};
      for (const [label, value] of Object.entries(rawBoxes)) {
        if (tmpl === "HYDRATING_MOISTURIZER" && label.includes("ادعای آبرسانی")) mapped.claimed_benefits = value;
        else mapped[`template:${tmpl}:${label}`] = value;
      }
"@)
  $c = $c.Replace('setSkinBoxValues(boxes);','setSkinBoxValues(mapped);')
}

$oldPl = 'onChange={(e) => { setField("product_line", e.target.value); if (e.target.value !== "SKIN") setSkinTemplate(""); }}'
if ($c.Contains($oldPl)) {
  $c = $c.Replace($oldPl, @"
onChange={(e) => {
                const v = e.target.value;
                setField("product_line", v);
                if (v !== "SKIN") { setSkinTemplate(""); return; }
                if (intro.trim() && !isApprovedSevenProduct) {
                  const tmpl = suggestSkinTemplateFromText(intro);
                  setSkinTemplate(tmpl);
                  const rawBoxes = suggestSkinBoxValuesFromText(intro, tmpl);
                  const mapped: Record<string, string> = {};
                  for (const [label, value] of Object.entries(rawBoxes)) {
                    if (tmpl === "HYDRATING_MOISTURIZER" && label.includes("ادعای آبرسانی")) mapped.claimed_benefits = value;
                    else mapped[`template:${tmpl}:${label}`] = value;
                  }
                  setSkinBoxValues(mapped);
                }
              }}
"@)
}

Set-Content -Path $file -Value $c -Encoding UTF8 -NoNewline
$v = Get-Content $file -Raw
$report = @(
  "cleanIdentity=$($v -match 'cleanIdentityText')",
  "canEdit=$($v -match 'canEditSkinBoxes')",
  "mapped=$($v -match 'setSkinBoxValues\(mapped\)')",
  "gateOpen=$(-not ($v -match 'canSaveSkinEvidenceDraft\s*=\s*[\s\S]{0,80}isApprovedSevenProduct'))"
) -join "`n"
Write-Host $report
$report | Out-String | Set-Clipboard
if ($report -notmatch 'True') { throw 'Patch verification failed' }
Write-Host 'PATCH_OK'
