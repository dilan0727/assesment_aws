# Submission Guide

This is the cleanest way to present the work if the hiring team is comfortable receiving the submission while Bedrock is still account-blocked.

## Include these artifacts

- repository source code
- `README.md`
- `docs/INDEX.md`
- `docs/DEPLOYMENT_STATUS.md`
- `docs/LOCAL_EVIDENCE.md`
- `docs/LANGFUSE_SETUP.md`
- `docs/LANGFUSE_LOCAL_DEMO.md`
- `docs/EVIDENCE_CHECKLIST.md`
- `notebooks/demo_invocation.ipynb`

## Include these screenshots

- AgentCore runtime in `READY` state
- AgentCore endpoint in `READY` state
- Cognito user pool and app client
- Service Quotas showing applied Bedrock quota at `0`
- the Bedrock `ThrottlingException`
- Langfuse tracing view
- one opened Langfuse trace with input, output, metadata, and observation tree

## Recommended narrative

1. The solution is implemented end to end.
2. The infrastructure is deployed on AWS.
3. Cognito authentication and AgentCore hosting are in place.
4. Langfuse tracing is integrated and validated.
5. The only missing production behavior is live Bedrock inference, blocked by the AWS account quota rather than by application code.
6. A reproducible local execution path is included so the reviewer can still validate the backend, SSE flow, retrieval layer, and tracing behavior.

## Short positioning statement

```text
The application is implemented and deployed on AWS. Bedrock model invocation is currently blocked by an account-level quota issue, so the submission includes both deployed AWS evidence and a reproducible local validation path with Langfuse traces.
```

## What to do once AWS enables Bedrock

- rerun the notebook against the deployed AgentCore runtime
- capture a successful hosted model response
- capture the corresponding Langfuse trace for the hosted execution

## Packaging recommendation

To create a clean handoff folder without local binaries, logs, or secrets:

```powershell
cd C:\Users\ADMIN\Documents\ASSESMENT\AWS
.\scripts\prepare_submission_bundle.ps1
```
