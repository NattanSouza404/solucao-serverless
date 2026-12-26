output "api_gateway_url" {
  value = "http://localhost:4566/_aws/execute-api/${aws_api_gateway_rest_api.this.id}/${var.stage_name}"
}