# Langfuse Local Demo

If Bedrock remains unavailable in AWS, you can still demonstrate real Langfuse traces using the local execution path.

## Where the keys come from

According to the official Langfuse documentation, project API keys are available in the project settings and are also shown when a new project is created.

References:

- https://langfuse.com/faq/all/where-are-langfuse-api-keys
- https://langfuse.com/docs/get-started
- https://langfuse.com/docs/admin-api

## Run the local Langfuse demo

```powershell
cd C:\Users\ADMIN\Documents\ASSESMENT\AWS
.\scripts\run_local_langfuse_demo.ps1 -PublicKey "pk-lf-..." -SecretKey "sk-lf-..." -LangfuseHost "https://us.cloud.langfuse.com"
```

To change the question:

```powershell
.\scripts\run_local_langfuse_demo.ps1 -PublicKey "pk-lf-..." -SecretKey "sk-lf-..." -LangfuseHost "https://us.cloud.langfuse.com" -Question "What were the stock prices for Amazon in Q4 last year?"
```

## What to capture

- the PowerShell output of the script
- the Langfuse Tracing view
- one opened trace showing input, output, metadata, and the observation tree

## What this validates

- Langfuse tracing is active
- the backend emits traces for real runs
- the local execution path is observable end to end
- the tracing setup is aligned with the current Langfuse SDK approach using `LANGFUSE_BASE_URL` and trace attributes such as session, user, tags, and metadata

## Why this matters

This does not replace AWS-hosted evidence, but it does prove that observability is implemented correctly and that the application can emit usable traces even while Bedrock remains account-blocked.
