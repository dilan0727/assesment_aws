param(
    [Parameter(Mandatory = $true)]
    [string]$PublicKey,

    [Parameter(Mandatory = $true)]
    [string]$SecretKey,

    [string]$LangfuseHost = "https://cloud.langfuse.com"
)

$ErrorActionPreference = "Stop"

$repoRoot = Split-Path -Parent $PSScriptRoot
$tfvarsPath = Join-Path $repoRoot "terraform\terraform.tfvars"

if (-not (Test-Path $tfvarsPath)) {
    throw "terraform.tfvars not found at $tfvarsPath"
}

$content = Get-Content $tfvarsPath -Raw

$patterns = @{
    'langfuse_public_key' = $PublicKey
    'langfuse_secret_key' = $SecretKey
}

foreach ($name in $patterns.Keys) {
    $value = $patterns[$name].Replace('\', '\\').Replace('"', '\"')
    if ($content -match "(?m)^\s*$name\s*=") {
        $content = [regex]::Replace($content, "(?m)^\s*$name\s*=\s*"".*""\s*$", "$name = ""$value""")
    } else {
        $content = $content.TrimEnd() + [Environment]::NewLine + "$name = ""$value""" + [Environment]::NewLine
    }
}

$hostValue = $LangfuseHost.Replace('\', '\\').Replace('"', '\"')
if ($content -match "(?m)^\s*langfuse_host\s*=") {
    $content = [regex]::Replace($content, "(?m)^\s*langfuse_host\s*=\s*"".*""\s*$", "langfuse_host = ""$hostValue""")
} else {
    $content = $content.TrimEnd() + [Environment]::NewLine + "langfuse_host = ""$hostValue""" + [Environment]::NewLine
}

Set-Content -Path $tfvarsPath -Value $content -Encoding ASCII

Write-Host "Updated terraform/terraform.tfvars with Langfuse values."
Write-Host "Next step:"
Write-Host "  .\tools\terraform\1.14.9\terraform.exe -chdir=terraform apply -auto-approve"
