resource "aws_api_gateway_rest_api" "this" {
  name        = "monitor-api-${var.environment}"
  description = "Monitor API Gateway"

  tags = {
    "ms-custom-id" = "monitor-api-${var.environment}"
  }
}
