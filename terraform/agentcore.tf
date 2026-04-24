locals {
  image_uri             = var.container_image_uri != "" ? var.container_image_uri : "${aws_ecr_repository.agent.repository_url}:latest"
  cognito_discovery_url = "https://cognito-idp.${var.aws_region}.amazonaws.com/${aws_cognito_user_pool.this.id}/.well-known/openid-configuration"
}

resource "aws_bedrockagentcore_agent_runtime" "this" {
  count = var.enable_agentcore_runtime ? 1 : 0

  agent_runtime_name = var.project_name
  role_arn           = aws_iam_role.agentcore_runtime.arn
  description        = "FastAPI LangGraph agent for AMZN stock and Amazon filing research."

  agent_runtime_artifact {
    container_configuration {
      container_uri = local.image_uri
    }
  }

  network_configuration {
    network_mode = "PUBLIC"
  }

  protocol_configuration {
    server_protocol = "HTTP"
  }

  authorizer_configuration {
    custom_jwt_authorizer {
      discovery_url    = local.cognito_discovery_url
      allowed_audience = [aws_cognito_user_pool_client.notebook.id]
    }
  }

  request_header_configuration {
    request_header_allowlist = ["Authorization"]
  }

  environment_variables = {
    AWS_REGION            = var.aws_region
    LLM_PROVIDER          = var.llm_provider
    BEDROCK_MODEL_ID      = var.bedrock_model_id
    DOCS_DIR              = "base de conocimiento"
    RETRIEVAL_TOP_K       = "5"
    COGNITO_AUTH_DISABLED = "false"
    COGNITO_USER_POOL_ID  = aws_cognito_user_pool.this.id
    COGNITO_APP_CLIENT_ID = aws_cognito_user_pool_client.notebook.id
    LANGFUSE_PUBLIC_KEY   = var.langfuse_public_key
    LANGFUSE_SECRET_KEY   = var.langfuse_secret_key
    LANGFUSE_BASE_URL     = var.langfuse_host
    LANGFUSE_HOST         = var.langfuse_host
    LANGFUSE_TRACING_ENVIRONMENT = "production"
  }
}

resource "aws_bedrockagentcore_agent_runtime_endpoint" "default" {
  count = var.enable_agentcore_runtime ? 1 : 0

  name                  = "default"
  agent_runtime_id      = aws_bedrockagentcore_agent_runtime.this[0].agent_runtime_id
  agent_runtime_version = aws_bedrockagentcore_agent_runtime.this[0].agent_runtime_version
  description           = "Default endpoint for the AMZN stock research agent."
}

