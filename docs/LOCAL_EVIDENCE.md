# Local Evidence

This document provides functional evidence that the application works independently of the current Bedrock quota restriction on the AWS account.

## Validated execution mode

The backend was run with:

```text
LLM_PROVIDER=local
COGNITO_AUTH_DISABLED=true
```

## Verified health response

```json
{
  "status": "ok",
  "app": "amzn-stock-agent",
  "docs_dir": "C:\\Users\\ADMIN\\Documents\\ASSESMENT\\AWS\\base de conocimiento",
  "chunks": 421,
  "auth_disabled": true,
  "llm_provider": "local"
}
```

## Verified agent behavior

The `/chat/stream` endpoint returned a successful SSE response for:

```text
What is the total amount of office space Amazon owned in North America in 2024?
```

The result included retrieval evidence from:

```text
Amazon-2024-Annual-Report.pdf, page 30
Office space 29,551 leased and 9,104 owned in North America
```

## Reproduce locally

```powershell
cd C:\Users\ADMIN\Documents\ASSESMENT\AWS
.\scripts\run_local_demo.ps1
```

To test a different question:

```powershell
.\scripts\run_local_demo.ps1 -Question "What were the stock prices for Amazon in Q4 last year?"
```

## What this proves

- The FastAPI backend runs correctly.
- The SSE endpoint works correctly.
- The PDF knowledge base loads and indexes the provided documents.
- The retrieval layer returns the expected source evidence.
- The agent wiring and local tool flow are operational.

## What this does not prove

It does not prove live Bedrock inference in AWS. That part remains blocked by the account-level Bedrock quota issue documented in `DEPLOYMENT_STATUS.md`.
