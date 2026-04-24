output "ecr_repository_url" {
  value = aws_ecr_repository.agent.repository_url
}

output "cognito_user_pool_id" {
  value = aws_cognito_user_pool.this.id
}

output "cognito_app_client_id" {
  value = aws_cognito_user_pool_client.notebook.id
}

output "cognito_issuer" {
  value = "https://cognito-idp.${var.aws_region}.amazonaws.com/${aws_cognito_user_pool.this.id}"
}

output "agent_runtime_id" {
  value = try(aws_bedrockagentcore_agent_runtime.this[0].agent_runtime_id, null)
}

output "agent_runtime_arn" {
  value = try(aws_bedrockagentcore_agent_runtime.this[0].agent_runtime_arn, null)
}

output "agent_runtime_endpoint_arn" {
  value = try(aws_bedrockagentcore_agent_runtime_endpoint.default[0].agent_runtime_endpoint_arn, null)
}

output "demo_username" {
  value = var.create_demo_user ? var.demo_user_email : null
}
