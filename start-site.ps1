# Serve the built site locally and open the Network Intelligence page in a new browser window.
#   powershell -ExecutionPolicy Bypass -File .\start-site.ps1            (serve what is already built)
#   powershell -ExecutionPolicy Bypass -File .\start-site.ps1 -Build     (rebuild first)
# Uses the portable Node in .tools\node if there is one, else the Node on PATH. Stop it with Ctrl+C.
param([switch]$Build, [int]$Port = 4173, [string]$Page = "intelligence/")
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$node = Join-Path $root ".tools\node"
if (Test-Path $node) { $env:Path = "$node;$env:Path" }
Set-Location (Join-Path $root "site")
if ($Build -or -not (Test-Path "dist\index.html")) { npm run build; if (-not $?) { exit 1 } }
Start-Job -ScriptBlock { param($u) Start-Sleep -Seconds 3; Start-Process $u } -ArgumentList "http://localhost:$Port/$Page" | Out-Null
npx vite preview --port $Port --strictPort
