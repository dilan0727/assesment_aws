param(
    [Parameter(Mandatory=$true)][string]$AwsRegion,
    [Parameter(Mandatory=$true)][string]$EcrRepositoryUrl,
    [string]$ImageTag = "latest"
)

$ErrorActionPreference = "Stop"

aws ecr get-login-password --region $AwsRegion | docker login --username AWS --password-stdin ($EcrRepositoryUrl.Split('/')[0])
docker build -t "$EcrRepositoryUrl`:$ImageTag" .
docker push "$EcrRepositoryUrl`:$ImageTag"
Write-Host "Pushed image: $EcrRepositoryUrl`:$ImageTag"
