variable "environment" {
  description = "Environment name"
  type        = string
}

variable "account_id" {
  description = "AWS account ID"
  type        = string
}

variable "aws_endpoint_url" {
  description = "AWS endpoint URL for local testing"
  type        = string
  default     = null
}