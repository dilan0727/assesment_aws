# Evidence Index

This folder contains the reviewer-facing evidence that supports the implementation and deployment notes in `docs/`.

## Recommended order

1. `summary_responses.txt`  
   Short summary of the most useful local validation runs.
2. `langfuse_trace_view.png`  
   Langfuse tracing table showing real observations from the application.
3. `langfuse_session_view.png`  
   Additional Langfuse view showing grouped execution evidence.
4. `bedrock_quota_zero.png`  
   AWS Service Quotas screenshot showing the account-level Bedrock blocker.
5. `local_stream_response_1.png` and `local_stream_response_2.png`  
   Local streaming responses proving that the app works without Bedrock access.
6. `local_agent_responses.txt`  
   Full raw appendix with SSE output for every tested question.

## What this folder is meant to show

- the application runs locally
- the streaming endpoint emits valid SSE output
- retrieval over the Amazon documents works
- Langfuse tracing is integrated and receiving data
- the remaining AWS blocker is quota-related, not an application failure

## Important context

The AWS account used for the assignment is currently blocked from Bedrock inference by an applied quota of `0` daily invocation tokens for the Amazon Nova models. Because of that, this evidence set intentionally includes both:

- AWS deployment evidence
- local functional evidence

That combination makes the implementation reviewable even without live Bedrock access.
