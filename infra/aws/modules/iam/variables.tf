variable "role_name" {
  description = "IAM role name"
  type        = string
}

variable "account_id" {
  description = "AWS account ID"
  type        = string
}

variable "environment" {
  description = "Environment name"
  type        = string
}

variable "queue_arn" {
  description = "ARN of the SQS queue"
  type        = string
}