# Delivery Email

Hello,

Please find attached my submission for the AWS AI Team Lead take-home assignment.

The solution is implemented end to end and deployed on AWS, including:

- a FastAPI backend
- LangGraph-based agent orchestration
- Cognito authentication
- Amazon Bedrock AgentCore Runtime deployment
- Terraform infrastructure
- retrieval over the provided Amazon PDFs
- stock market tools using `yfinance`
- streaming responses via SSE
- Langfuse tracing
- a reproducible notebook for validation

At the moment, Amazon Bedrock model invocation is blocked at the AWS account level because the applied quota for the Amazon Nova models is `0` and marked as not adjustable in Service Quotas. Because of that, Bedrock Runtime calls return `ThrottlingException: Too many tokens per day`.

To make the submission fully reviewable despite that AWS account limitation, I am including:

- deployed AWS infrastructure evidence
- the source code and Terraform configuration
- the prepared notebook for AgentCore invocation
- a reproducible local validation path showing backend behavior, SSE streaming, retrieval output, and Langfuse traces

The local validation path successfully retrieves the office-space fact from the Amazon 2024 Annual Report and confirms that the application flow works independently of the Bedrock quota issue.

Supporting notes are included in:

- `docs/INDEX.md`
- `docs/DEPLOYMENT_STATUS.md`
- `docs/LOCAL_EVIDENCE.md`
- `docs/SUBMISSION_GUIDE.md`

Thank you for your time.
