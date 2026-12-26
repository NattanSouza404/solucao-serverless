variable "name" {
  description = "Name for the schedule rule"
  type        = string
}

variable "schedule_expression" {
  description = "Schedule expression (e.g. rate(1 minute))"
  type        = string
}

variable "lambda_function_name" {
  description = "Name of the Lambda function to invoke"
  type        = string
}

variable "lambda_arn" {
  description = "ARN of the Lambda function to invoke"
  type        = string
}
