param(
    [string]$OutputDir = "submission_bundle"
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$bundleRoot = Join-Path $repoRoot $OutputDir

if (Test-Path $bundleRoot) {
    Remove-Item -Recurse -Force $bundleRoot
}

New-Item -ItemType Directory -Path $bundleRoot | Out-Null

$copyTargets = @(
    ".env.example",
    ".gitignore",
    "Dockerfile",
    "README.md",
    "requirements.txt",
    "app",
    "base de conocimiento",
    "docs",
    "EVIDENCES",
    "notebooks",
    "scripts",
    "terraform",
    "tests"
)

foreach ($target in $copyTargets) {
    $source = Join-Path $repoRoot $target
    if (Test-Path $source) {
        Copy-Item -Recurse -Force $source $bundleRoot
    }
}

$pathsToRemove = @(
    "terraform\terraform.tfvars",
    "terraform\terraform.tfstate",
    "terraform\terraform.tfstate.backup",
    "terraform\.terraform",
    "tools",
    ".venv",
    ".pytest_cache",
    "server.out.log",
    "server.err.log",
    ".server.pid"
)

foreach ($relative in $pathsToRemove) {
    $full = Join-Path $bundleRoot $relative
    if (Test-Path $full) {
        Remove-Item -Recurse -Force $full
    }
}

Get-ChildItem -Path $bundleRoot -Recurse -Directory -Filter "__pycache__" -ErrorAction SilentlyContinue |
    Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

Get-ChildItem -Path $bundleRoot -Recurse -File -Include "*.pyc" -ErrorAction SilentlyContinue |
    Remove-Item -Force -ErrorAction SilentlyContinue

Write-Host "Submission bundle created at: $bundleRoot"
Write-Host ""
Write-Host "Recommended final checks:"
Write-Host "  - verify terraform/terraform.tfvars is not included"
Write-Host "  - verify tools/ and .venv/ are not included"
Write-Host "  - verify EVIDENCES/ is included"
