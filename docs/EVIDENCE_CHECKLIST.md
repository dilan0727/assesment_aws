# Evidence Checklist

Use this checklist before sending the submission.

## Required screenshots

- AgentCore runtime in `READY`
- AgentCore endpoint in `READY`
- Cognito User Pool and App Client
- Service Quotas page showing applied Bedrock quota at `0`
- Bedrock `ThrottlingException`
- Langfuse tracing table
- one opened Langfuse trace with:
  - input
  - output
  - metadata
  - observation tree

## Optional but strong additions

- local PowerShell run of `run_local_demo.ps1`
- local PowerShell run of `run_local_langfuse_demo.ps1`
- notebook authentication cell output
- notebook streaming output

## Before sending

- do not include real API keys
- do not include `terraform/terraform.tfvars`
- do not include `tools/`
- do not include `.venv/`
- do not include `server.out.log`, `server.err.log`, or `.server.pid`

## Safe packaging

Use:

```powershell
cd C:\Users\ADMIN\Documents\ASSESMENT\AWS
.\scripts\prepare_submission_bundle.ps1
```

This creates a clean `submission_bundle` folder without local secrets or build artifacts and includes the reviewer-facing `EVIDENCES/` folder.
