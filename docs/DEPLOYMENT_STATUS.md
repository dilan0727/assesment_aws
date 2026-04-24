# Deployment Status

Date: 2026-04-23

## Summary

The application is implemented and deployed on AWS. The remaining blocker is Amazon Bedrock model invocation for this AWS account, which currently has an applied daily token quota of `0` for the Amazon Nova models used by the runtime.

## Completed work

- AWS account configured with the `assessment-deployer` IAM user.
- Local Terraform binary available at `tools/terraform/1.14.9/terraform.exe`.
- Local AWS CLI available through `scripts/aws.ps1`.
- Docker image built for `linux/arm64` and pushed to ECR.
- Cognito User Pool and App Client created.
- Demo user created: `demo@example.com`.
- Amazon Bedrock AgentCore Runtime created and updated through Terraform.
- Runtime endpoint `default` created and left in `READY` state.
- Cognito `IdToken` validation wired to the AgentCore runtime authorizer.
- SSE responses verified end to end through the container.
- Langfuse credentials injected into the runtime.
- Langfuse tracing validated locally with real traces in the Langfuse UI.

## Current deployed resources

```text
AWS_REGION=us-east-1
AGENT_RUNTIME_ARN=arn:aws:bedrock-agentcore:us-east-1:448016109699:runtime/amzn_stock_agent-VM82bN6tC4
AGENT_RUNTIME_ID=amzn_stock_agent-VM82bN6tC4
COGNITO_USER_POOL_ID=us-east-1_ytn3WvKXi
COGNITO_APP_CLIENT_ID=2vtptlrrn9gq8prp8b6qrqiti7
ECR_REPOSITORY_URL=448016109699.dkr.ecr.us-east-1.amazonaws.com/amzn-stock-agent
BEDROCK_MODEL_ID=us.amazon.nova-lite-v1:0
LANGFUSE_BASE_URL=https://us.cloud.langfuse.com
```

## Current blocker

The AgentCore runtime receives the request correctly, but Bedrock returns:

```text
ThrottlingException: Too many tokens per day, please wait before trying again.
```

This is not an application bug. The AWS account shows an applied Bedrock daily token quota of `0` for the relevant Amazon Nova models, and the quota is marked as not adjustable in the Service Quotas console.

## Retry command

From `C:\Users\ADMIN\Documents\ASSESMENT\AWS`:

```powershell
nslookup bedrock-agentcore.us-east-1.amazonaws.com | Out-Null
$token = .\scripts\aws.ps1 cognito-idp initiate-auth --client-id 2vtptlrrn9gq8prp8b6qrqiti7 --auth-flow USER_PASSWORD_AUTH --auth-parameters "USERNAME=demo@example.com,PASSWORD=ChangeMe123!" --region us-east-1 --query 'AuthenticationResult.IdToken' --output text
$arn = 'arn:aws:bedrock-agentcore:us-east-1:448016109699:runtime/amzn_stock_agent-VM82bN6tC4'
$escaped = [System.Uri]::EscapeDataString($arn)
$url = "https://bedrock-agentcore.us-east-1.amazonaws.com/runtimes/$escaped/invocations?qualifier=default"
$session = [guid]::NewGuid().ToString()
$body = @{ query = 'What is the total amount of office space Amazon owned in North America in 2024?'; session_id = $session } | ConvertTo-Json -Compress
$body | Set-Content -Encoding ASCII tools\downloads\invoke-body.json
curl.exe --ssl-no-revoke -L --fail-with-body --show-error --max-time 300 -X POST $url -H "Authorization: Bearer $token" -H "Accept: text/event-stream" -H "Content-Type: application/json" -H "X-Amzn-Bedrock-AgentCore-Runtime-Session-Id: $session" --data-binary '@tools\downloads\invoke-body.json'
```

## What is ready for review today

- Terraform infrastructure
- FastAPI backend
- LangGraph orchestration
- Cognito authentication
- AgentCore deployment
- ECR image publishing
- Langfuse integration
- Reproducible local evidence

## What becomes immediately testable once Bedrock quota is enabled

- Full notebook execution against the deployed AgentCore runtime
- End-to-end model responses from Bedrock
- Matching Langfuse traces for AWS-hosted runs
