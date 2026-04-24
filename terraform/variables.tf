variable "aws_region" {
  type        = string
  default     = "us-east-1"
  description = "AWS region for Cognito, ECR, and Bedrock AgentCore."
}

variable "project_name" {
  type        = string
  default     = "amzn_stock_agent"
  description = "AgentCore runtime names must use letters, numbers, and underscores."
}

variable "enable_agentcore_runtime" {
  type        = bool
  default     = false
  description = "Set true after pushing a Docker image to ECR."
}

variable "container_image_uri" {
  type        = string
  default     = ""
  description = "Full ECR image URI, for example 123456789012.dkr.ecr.us-east-1.amazonaws.com/amzn-stock-agent:latest."
}

variable "bedrock_model_id" {
  type    = string
  default = "us.amazon.nova-lite-v1:0"
}

variable "llm_provider" {
  type    = string
  default = "bedrock"
  validation {
    condition     = contains(["bedrock", "openai", "local"], var.llm_provider)
    error_message = "llm_provider must be bedrock, openai, or local."
  }
}

variable "langfuse_public_key" {
  type        = string
  default     = ""
  description = "Langfuse public key."
}

variable "langfuse_secret_key" {
  type        = string
  default     = ""
  sensitive   = true
  description = "Langfuse secret key."
}

variable "langfuse_host" {
  type    = string
  default = "https://cloud.langfuse.com"
}

variable "create_demo_user" {
  type        = bool
  default     = true
  description = "Create a Cognito demo user for the notebook. Change password on first login if needed."
}

variable "demo_user_email" {
  type    = string
  default = "demo@example.com"
}

variable "demo_user_temp_password" {
  type      = string
  default   = "ChangeMe123!"
  sensitive = true
}
