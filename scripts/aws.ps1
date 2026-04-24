param(
    [Parameter(ValueFromRemainingArguments = $true)]
    [string[]]$Args
)

$root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
$aws = Join-Path $root "tools\awscliv2\Amazon\AWSCLIV2\aws.exe"

if (-not (Test-Path $aws)) {
    throw "Local AWS CLI not found at $aws"
}

& $aws @Args
