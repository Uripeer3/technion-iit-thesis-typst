param(
  [string]$InputFile = "thesis.typ",
  [string]$OutputFile = "thesis.pdf"
)

$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
$FontPath = Join-Path $Root "fonts\vendor"
$BundledTypst = Join-Path $Root ".tools\typst\typst.exe"

if (-not (Test-Path -LiteralPath $FontPath)) {
  throw "Vendored font path not found: $FontPath"
}

$env:TYPST_FONT_PATHS = if ([string]::IsNullOrWhiteSpace($env:TYPST_FONT_PATHS)) {
  $FontPath
} elseif ($env:TYPST_FONT_PATHS.Split([IO.Path]::PathSeparator) -contains $FontPath) {
  $env:TYPST_FONT_PATHS
} else {
  $env:TYPST_FONT_PATHS + [IO.Path]::PathSeparator + $FontPath
}

$Typst = if ($env:TYPST_BIN) {
  $env:TYPST_BIN
} elseif (Test-Path -LiteralPath $BundledTypst) {
  $BundledTypst
} else {
  "typst"
}

& $Typst watch --root $Root --font-path $FontPath (Join-Path $Root $InputFile) (Join-Path $Root $OutputFile)
exit $LASTEXITCODE
