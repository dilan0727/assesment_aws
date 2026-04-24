param(
    [switch]$SetCurrentSession,
    [string]$OutputPath = ""
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$terraform = Join-Path $repoRoot "tools\terraform\1.14.9\terraform.exe"
$tfvarsPath = Join-Path $repoRoot "terraform\terraform.tfvars"

if (-not (Test-Path $terraform)) {
    throw "Terraform binary not found at $terraform"
}

$terraformDir = Join-Path $repoRoot "terraform"
$outputsJson = & $terraform "-chdir=$terraformDir" output -json
if (-not $outputsJson) {
    throw "Terraform outputs are empty."
}

$outputs = $outputsJson | ConvertFrom-Json

$langfusePublic = ""
$langfuseSecret = ""
$langfuseHost = "https://cloud.langfuse.com"

if (Test-Path $tfvarsPath) {
    $tfvars = Get-Content $tfvarsPath -Raw
    if ($tfvars -match '(?m)^\s*langfuse_public_key\s*=\s*"([^"]*)"') { $langfusePublic = $Matches[1] }
    if ($tfvars -match '(?m)^\s*langfuse_secret_key\s*=\s*"([^"]*)"') { $langfuseSecret = $Matches[1] }
    if ($tfvars -match '(?m)^\s*langfuse_host\s*=\s*"([^"]*)"') { $langfuseHost = $Matches[1] }
}

$lines = @(
    '$env:AWS_REGION="us-east-1"'
    ('$env:COGNITO_APP_CLIENT_ID="' + $outputs.cognito_app_client_id.value + '"')
    ('$env:COGNITO_USERNAME="' + $outputs.demo_username.value + '"')
    '$env:COGNITO_PASSWORD="ChangeMe123!"'
    '$env:COGNITO_NEW_PASSWORD="ChangeMe123!"'
    ('$env:AGENT_RUNTIME_ARN="' + $outputs.agent_runtime_arn.value + '"')
    '$env:AGENTCORE_QUALIFIER="default"'
)

if ($langfusePublic) { $lines += '$env:LANGFUSE_PUBLIC_KEY="' + $langfusePublic + '"' }
if ($langfuseSecret) { $lines += '$env:LANGFUSE_SECRET_KEY="' + $langfuseSecret + '"' }
if ($langfuseHost) {
    $lines += '$env:LANGFUSE_BASE_URL="' + $langfuseHost + '"'
    $lines += '$env:LANGFUSE_HOST="' + $langfuseHost + '"'
}
$lines += '$env:LANGFUSE_TRACING_ENVIRONMENT="production"'

$scriptText = ($lines -join [Environment]::NewLine) + [Environment]::NewLine

if (-not $OutputPath) {
    $OutputPath = Join-Path $repoRoot "tools\downloads\notebook-env.ps1"
}

$outputDir = Split-Path -Parent $OutputPath
if ($outputDir -and -not (Test-Path $outputDir)) {
    New-Item -ItemType Directory -Path $outputDir | Out-Null
}

Set-Content -Path $OutputPath -Value $scriptText -Encoding ASCII

Write-Host "Wrote notebook environment script to $OutputPath"
Write-Host ""
Write-Host "Run this in PowerShell before opening the notebook:"
Write-Host "  . `"$OutputPath`""

if ($SetCurrentSession) {
    . $OutputPath
    Write-Host ""
    Write-Host "Environment variables loaded into the current PowerShell session."
}
