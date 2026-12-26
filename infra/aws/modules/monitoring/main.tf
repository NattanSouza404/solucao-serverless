module "dynamodb" {
  source      = "../dynamodb"
  environment = var.environment

  tables = local.tables
  tags   = local.default_tags
}

module "api_gateway" {
  source = "../api_gateway"

  environment          = var.environment
  stage_name           = var.environment
  lambda_function_name = module.lambda_api.function_name
  lambda_invoke_arn    = module.lambda_api.invoke_arn
}

module "lambda_api" {
  source        = "../lambda"
  function_name = "monitor-api-${var.environment}"
  handler       = "presentation.monitor_api.handler"
  environment   = var.environment
  role_arn      = module.iam_lambda.role_arn

  environment_variables = merge(
    {
      MONITOR_TABLE      = module.dynamodb.table_names["monitors"]
      CHECK_RESULT_TABLE = module.dynamodb.table_names["check-results"]
      INCIDENT_TABLE     = module.dynamodb.table_names["incidents"]
      CHECK_QUEUE_URL    = module.check_queue.queue_url
    },
    var.aws_endpoint_url != null ? {
      AWS_ENDPOINT_URL = var.aws_endpoint_url
    } : {}
  )
}

module "iam_lambda" {
  source    = "../iam"
  role_name = "monitor-lambda-role-${var.environment}"

  environment = var.environment
  queue_arn   = module.check_queue.queue_url
  account_id  = var.account_id
}

module "check_queue" {
  source     = "../sqs"
  queue_name = "monitor-checks-${var.environment}"
}