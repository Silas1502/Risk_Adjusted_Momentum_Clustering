param(
    [ValidateSet("full", "monthly", "financial", "m2-m3-only")]
    [string]$Mode = "monthly",
    [switch]$DryRun
)

$ErrorActionPreference = "Stop"
$RepoRoot = (Resolve-Path (Join-Path $PSScriptRoot "..")).Path
Set-Location $RepoRoot

$LogDir = Join-Path $RepoRoot "logs"
if (-not (Test-Path $LogDir)) {
    New-Item -ItemType Directory -Path $LogDir | Out-Null
}

$Timestamp = Get-Date -Format "yyyyMMdd_HHmmss"
$LogFile = Join-Path $LogDir "pipeline_${Mode}_${Timestamp}.log"

$VenvPython = Join-Path $RepoRoot ".venv\Scripts\python.exe"
$PythonExe = "python"
if (Test-Path $VenvPython) {
    & $VenvPython -c "import pyarrow, sklearn, pandas" 2>$null
    if ($LASTEXITCODE -eq 0) {
        $PythonExe = $VenvPython
    }
}

$ArgsList = @("scripts/run_full_pipeline.py", "--mode", $Mode)
if ($DryRun) {
    $ArgsList += "--dry-run"
}

& $PythonExe @ArgsList *>&1 | Tee-Object -FilePath $LogFile
exit $LASTEXITCODE
