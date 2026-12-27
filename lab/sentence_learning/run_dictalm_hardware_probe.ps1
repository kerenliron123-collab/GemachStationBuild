param(
    [string]$OutputDir = (Join-Path $PSScriptRoot "..\..\artifacts\dictalm-hardware-preflight"),
    [double]$MinFreeVramGb = 8
)

$ErrorActionPreference = "Stop"

$pythonCommand = Get-Command python -ErrorAction SilentlyContinue
if (-not $pythonCommand) {
    throw "Python was not found on PATH. Install Python 3.10+ and reopen PowerShell."
}

$pythonScript = Join-Path $PSScriptRoot "dictalm_environment_preflight.py"
if (-not (Test-Path -LiteralPath $pythonScript -PathType Leaf)) {
    throw "The preflight script was not found: $pythonScript"
}

$resolvedOutput = [System.IO.Path]::GetFullPath($OutputDir)
New-Item -ItemType Directory -Force -Path $resolvedOutput | Out-Null

Write-Host "Running NVIDIA/CUDA hardware-only inspection."
Write-Host "No model weights will be downloaded and no training will start."
Write-Host "Report folder: $resolvedOutput"

$arguments = @(
    $pythonScript,
    "--output-dir", $resolvedOutput,
    "--hardware-only",
    "--min-free-vram-gb", [string]$MinFreeVramGb
)
& $pythonCommand.Source @arguments

$exitCode = $LASTEXITCODE
$reportPath = Join-Path $resolvedOutput "environment-preflight.json"
if (Test-Path -LiteralPath $reportPath -PathType Leaf) {
    Write-Host ""
    Write-Host "Hardware report: $reportPath"
}

if ($exitCode -ne 0) {
    Write-Warning "The hardware probe did not pass. Read the JSON report for the exact reason."
}
exit $exitCode
