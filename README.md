# AMZN Stock Research Agent on AWS AgentCore

This repository is a take-home assignment implementation for an AI agent solution on AWS. It exposes a FastAPI streaming endpoint hosted by Amazon Bedrock AgentCore Runtime, uses Cognito for inbound user authorization, orchestrates a LangGraph ReAct agent, retrieves Amazon stock data with `yfinance`, and searches Amazon financial documents for retrieval-augmented answers.

## Assignment Coverage

- AWS AgentCore Runtime hosting a FastAPI container.
- AWS Cognito user pool and app client for inbound authorization.
- Python backend.
- LangGraph ReAct agent orchestration.
- Streaming event responses from LangGraph `.astream()` through FastAPI SSE.
- Langfuse Cloud callbacks for observability.
- `yfinance` tools:
  - `retrieve_realtime_stock_price`
  - `retrieve_historical_stock_price`
- Amazon document retrieval over:
  - `Amazon-2024-Annual-Report.pdf`
  - `AMZN-Q2-2025-Earnings-Release.pdf`
  - `AMZN-Q3-2025-Earnings-Release.pdf`
- Terraform infrastructure.
- Notebook demonstrating Cognito authentication, endpoint invocation, and Langfuse trace evidence.

## Submission Docs

The polished submission-facing documentation is in [`docs/INDEX.md`](./docs/INDEX.md). The most relevant files are:

- [`docs/DEPLOYMENT_STATUS.md`](./docs/DEPLOYMENT_STATUS.md)
- [`docs/LOCAL_EVIDENCE.md`](./docs/LOCAL_EVIDENCE.md)
- [`docs/LANGFUSE_SETUP.md`](./docs/LANGFUSE_SETUP.md)
- [`docs/LANGFUSE_LOCAL_DEMO.md`](./docs/LANGFUSE_LOCAL_DEMO.md)
- [`docs/SUBMISSION_GUIDE.md`](./docs/SUBMISSION_GUIDE.md)
- [`docs/EVIDENCE_CHECKLIST.md`](./docs/EVIDENCE_CHECKLIST.md)
- [`docs/DELIVERY_EMAIL.md`](./docs/DELIVERY_EMAIL.md)

Reviewer-ready artifacts are also collected in [`EVIDENCES/`](./EVIDENCES/):

- [`EVIDENCES/README.md`](./EVIDENCES/README.md)
- [`EVIDENCES/summary_responses.txt`](./EVIDENCES/summary_responses.txt)
- Langfuse screenshots
- Bedrock quota screenshot
- local run screenshots

## Suggested reviewer path

If you are opening the repository for the first time, this is the fastest path:

1. Read [`docs/DEPLOYMENT_STATUS.md`](./docs/DEPLOYMENT_STATUS.md)
2. Read [`docs/LOCAL_EVIDENCE.md`](./docs/LOCAL_EVIDENCE.md)
3. Open [`EVIDENCES/README.md`](./EVIDENCES/README.md)
4. Review [`notebooks/demo_invocation.ipynb`](./notebooks/demo_invocation.ipynb)
5. Run the local validation flow from [`docs/LANGFUSE_LOCAL_DEMO.md`](./docs/LANGFUSE_LOCAL_DEMO.md) if you want to reproduce the application behavior without relying on Bedrock access

## Project Structure

```text
.
|-- app/
|   |-- main.py                         # FastAPI app and streaming routes
|   |-- agent.py                        # LangGraph ReAct agent and .astream() streaming
|   |-- auth.py                         # Cognito JWT verification
|   |-- config.py                       # Environment settings
|   |-- rag/knowledge_base.py           # PDF loading and retrieval
|   |-- tools/stock_tools.py            # yfinance and document retrieval tools
|   `-- observability/langfuse.py       # Langfuse callback wiring
|-- base de conocimiento/               # Required Amazon source PDFs
|-- docs/                              # Submission-facing documentation
|-- EVIDENCES/                         # Screenshots and summarized validation outputs
|-- notebooks/demo_invocation.ipynb     # Required executable demo notebook
|-- scripts/build_and_push.ps1          # Docker build/push helper
|-- tests/                             # Focused regression tests
|-- terraform/                          # Cognito, ECR, IAM, AgentCore Runtime
|-- Dockerfile
|-- requirements.txt
`-- .env.example
```

## Local Development

Create and activate a virtual environment:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

For local testing without AWS auth or LLM keys, keep:

```text
LLM_PROVIDER=local
COGNITO_AUTH_DISABLED=true
```

Run the API:

```powershell
uvicorn app.main:app --reload --port 8080
```

Smoke test:

```powershell
Invoke-RestMethod http://localhost:8080/health
```

Stream a local request:

```powershell
$body = @{ query = "What is the total amount of office space Amazon owned in North America in 2024?" } | ConvertTo-Json
Invoke-WebRequest -Uri http://localhost:8080/chat/stream -Method POST -Body $body -ContentType "application/json"
```

## Production Environment Variables

Set these in AgentCore Runtime through Terraform:

```text
AWS_REGION=us-east-1
LLM_PROVIDER=bedrock
BEDROCK_MODEL_ID=us.amazon.nova-lite-v1:0
DOCS_DIR=base de conocimiento
COGNITO_AUTH_DISABLED=false
COGNITO_USER_POOL_ID=<terraform output>
COGNITO_APP_CLIENT_ID=<terraform output>
LANGFUSE_PUBLIC_KEY=<langfuse public key>
LANGFUSE_SECRET_KEY=<langfuse secret key>
LANGFUSE_BASE_URL=https://us.cloud.langfuse.com
LANGFUSE_HOST=https://us.cloud.langfuse.com
LANGFUSE_TRACING_ENVIRONMENT=production
```

`LLM_PROVIDER=openai` is also supported if you add `OPENAI_API_KEY` to the runtime environment.

## Deploy Infrastructure

AgentCore needs an existing container image. Deploy in two passes.

This workspace also includes a local AWS CLI v2 extracted from the official AWS MSI installer:

```powershell
.\scripts\aws.ps1 --version
```

This workspace already includes a local Terraform binary downloaded from HashiCorp:

```powershell
.\tools\terraform\1.14.9\terraform.exe version
```

On this Windows machine, if Terraform has DNS trouble reaching `registry.terraform.io`, set:

```powershell
$env:GODEBUG="netdns=cgo"
```

### 1. Create ECR and Cognito

```powershell
cd terraform
Copy-Item terraform.tfvars.example terraform.tfvars
..\tools\terraform\1.14.9\terraform.exe init
..\tools\terraform\1.14.9\terraform.exe apply
```

Capture outputs:

```powershell
..\tools\terraform\1.14.9\terraform.exe output ecr_repository_url
..\tools\terraform\1.14.9\terraform.exe output cognito_user_pool_id
..\tools\terraform\1.14.9\terraform.exe output cognito_app_client_id
```

### 2. Build and push the container

From the repository root:

```powershell
.\scripts\build_and_push.ps1 -AwsRegion us-east-1 -EcrRepositoryUrl <ecr_repository_url> -ImageTag latest
```

### 3. Enable AgentCore Runtime

Edit `terraform/terraform.tfvars`:

```hcl
enable_agentcore_runtime = true
container_image_uri = "<ecr_repository_url>:latest"
llm_provider = "bedrock"
langfuse_public_key = "pk-lf-..."
langfuse_secret_key = "sk-lf-..."
```

Apply again:

```powershell
cd terraform
..\tools\terraform\1.14.9\terraform.exe apply
```

Capture:

```powershell
..\tools\terraform\1.14.9\terraform.exe output agent_runtime_arn
..\tools\terraform\1.14.9\terraform.exe output agent_runtime_endpoint_arn
```

## Notebook Demo

Open `notebooks/demo_invocation.ipynb` and set these environment variables before running it:

```powershell
$env:AWS_REGION="us-east-1"
$env:COGNITO_APP_CLIENT_ID="<terraform output>"
$env:COGNITO_USERNAME="demo@example.com"
$env:COGNITO_PASSWORD="ChangeMe123!"
$env:COGNITO_NEW_PASSWORD="ChangeMe123!"
$env:AGENT_RUNTIME_ARN="<terraform output agent_runtime_arn>"
$env:AGENTCORE_QUALIFIER="default"
$env:LANGFUSE_PUBLIC_KEY="pk-lf-..."
$env:LANGFUSE_SECRET_KEY="sk-lf-..."
$env:LANGFUSE_BASE_URL="https://us.cloud.langfuse.com"
$env:LANGFUSE_TRACING_ENVIRONMENT="production"
```

For local testing instead of deployed AgentCore:

```powershell
$env:BASE_URL="http://localhost:8080"
```

The notebook runs the required queries:

1. What is the stock price for Amazon right now?
2. What were the stock prices for Amazon in Q4 last year?
3. Compare Amazon's recent stock performance to what analysts predicted in their reports.
4. I'm researching AMZN give me the current price and any relevant information about their AI business.
5. What is the total amount of office space Amazon owned in North America in 2024?

The final notebook cell calls the Langfuse public trace API and prints recent trace metadata. If API keys are not available, paste a Langfuse screenshot under that cell before submission.

## Important Implementation Notes

- The backend uses `/chat/stream` for direct HTTP testing and `/invocations` for AgentCore-compatible container invocation.
- The server returns `text/event-stream` events.
- The document retriever is intentionally local and reproducible: it loads the PDFs from `base de conocimiento` and ranks chunks with a lightweight TF-IDF style scorer.
- The Annual Report contains the validation fact for office space: as of December 31, 2024, Amazon lists North America office space with 9,104 thousand owned square feet.
- The prompt instructs the agent not to fabricate analyst predictions if the provided Amazon documents do not contain analyst forecasts.
