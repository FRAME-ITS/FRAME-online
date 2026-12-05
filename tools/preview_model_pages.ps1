# Local preview of FRAME Online with the generated model pages: the same steps as the CI
# (.github/workflows/ci.yml). See MAINTAINING.md.
#
#   .\tools\preview_model_pages.ps1                 # model and diagrams from the URLs in ci.yml
#   .\tools\preview_model_pages.ps1 -Areas F3       # one Functional Area only (faster)
#   .\tools\preview_model_pages.ps1 -Model C:\x\FRAME.qea -Zip C:\x\diagrams.zip   # local files (before upload)
#
# Then open http://127.0.0.1:8000/FRAME-online/ (Ctrl+C stops the server).
# Nothing is committed: docs/model/5.3/, .preview/ and mkdocs.preview.yml are in .gitignore.
param(
  [string]$Model = "",
  [string]$Zip   = "",
  [string]$Areas = ""      # e.g. "F3" or "F3 F6"; "" = all Functional Areas
)
# Windows PowerShell treats any stderr output of python as an error under 'Stop': check exit codes instead.
$ErrorActionPreference = 'Continue'
$repo = Split-Path $PSScriptRoot -Parent
Push-Location $repo
try {
  Write-Host "Branch: $(git branch --show-current)"
  $ci = Get-Content .github\workflows\ci.yml -Raw
  function CiValue($name) { if ($ci -match "(?m)^\s*$($name):\s*""?([^""\r\n]*)""?") { return $Matches[1].Trim() } else { return "" } }
  $version = CiValue 'FRAME_MODEL_VERSION'

  # 1. Model and diagrams: local files or the release assets named in ci.yml (cached in .preview\)
  New-Item -ItemType Directory -Force .preview | Out-Null
  if (-not $Model) {
    $Model = ".preview\model.qea"; $url = CiValue 'FRAME_MODEL_URL'
    Write-Host "Model: $url"; Invoke-WebRequest $url -OutFile $Model
  }
  if (-not $Zip) {
    $url = CiValue 'FRAME_DIAGRAMS_URL'
    if ($url) { $Zip = ".preview\diagrams.zip"; Write-Host "Diagrams: $url"; Invoke-WebRequest $url -OutFile $Zip }
  }

  # 2. MkDocs (once)
  cmd /c 'python -c "import material, mkdocs_macros" >nul 2>&1'
  if ($LASTEXITCODE -ne 0) {
    python -m pip install --user mkdocs-material mkdocs-macros-plugin
    if ($LASTEXITCODE -ne 0) { throw "pip install failed" }
  }

  # 3. Pages and menu (into a copy of mkdocs.yml)
  $out = "docs\model\5.3"
  if (Test-Path $out) { Remove-Item $out -Recurse -Force }
  if ($Zip) { Expand-Archive -Path $Zip -DestinationPath "$out\diagrams" -Force }
  Copy-Item mkdocs.yml mkdocs.preview.yml -Force
  $a = @(); if ($Areas) { $a = @('--areas') + $Areas.Split(' ') }
  python tools\model_pages.py $Model $out --version $version @a --nav mkdocs.preview.yml
  if ($LASTEXITCODE -ne 0) { throw "model_pages.py failed" }

  # 4. Serve (the first build of all areas takes several minutes on Windows)
  python -m mkdocs serve -f mkdocs.preview.yml
}
finally {
  Remove-Item mkdocs.preview.yml -ErrorAction SilentlyContinue
  Pop-Location
}
