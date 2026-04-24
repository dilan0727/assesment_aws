# Langfuse Setup

Langfuse is already integrated in the application. The remaining work is only operational: providing real credentials, updating the runtime, and capturing evidence.

## Create a Langfuse project

1. Open `https://cloud.langfuse.com` or `https://us.cloud.langfuse.com`
2. Create an organization if needed
3. Create a project, for example:

```text
amzn-stock-agent
```

4. Open the project settings
5. Copy the project-scoped API credentials:

- `LANGFUSE_PUBLIC_KEY`
- `LANGFUSE_SECRET_KEY`

## Update Terraform variables

```powershell
cd C:\Users\ADMIN\Documents\ASSESMENT\AWS
.\scripts\set_langfuse_keys.ps1 -PublicKey "pk-lf-..." -SecretKey "sk-lf-..." -LangfuseHost "https://us.cloud.langfuse.com"
```

## Apply the runtime update

```powershell
.\tools\terraform\1.14.9\terraform.exe -chdir=terraform apply -auto-approve
```

This pushes the following environment variables into the AgentCore runtime:

- `LANGFUSE_PUBLIC_KEY`
- `LANGFUSE_SECRET_KEY`
- `LANGFUSE_BASE_URL`
- `LANGFUSE_HOST`
- `LANGFUSE_TRACING_ENVIRONMENT`

## Prepare the notebook environment

```powershell
.\scripts\export_notebook_env.ps1
. .\tools\downloads\notebook-env.ps1
```

## Run the notebook

Open:

```text
notebooks/demo_invocation.ipynb
```

Capture evidence for:

- Cognito authentication
- streaming from the AgentCore endpoint
- Langfuse traces

## Note on the current AWS blocker

If Bedrock remains quota-limited, Langfuse will still be configured correctly, but the hosted run will stop at the Bedrock failure. In that case, use the local Langfuse flow from `LANGFUSE_LOCAL_DEMO.md` to provide trace evidence.
