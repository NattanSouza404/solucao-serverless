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
  queue_arn   = module.check_queue.queue_arn
  account_id  = var.account_id
}

module "check_queue" {
  source     = "../sqs"
  queue_name = "monitor-checks-${var.environment}"
}
module "lambda_dispatcher" {
  source        = "../lambda"
  function_name = "monitor-dispatcher-${var.environment}"
  handler       = "presentation.dispatcher.handler"
  environment   = var.environment
  role_arn      = module.iam_lambda.role_arn

  environment_variables = merge(
    {
      MONITOR_TABLE   = module.dynamodb.table_names["monitors"]
      CHECK_QUEUE_URL = module.check_queue.queue_url
    },
    var.aws_endpoint_url != null ? {
      AWS_ENDPOINT_URL = var.aws_endpoint_url
    } : {}
  )
}

module "lambda_worker" {
  source        = "../lambda"
  function_name = "monitor-worker-${var.environment}"
  handler       = "presentation.worker.handler"
  environment   = var.environment
  role_arn      = module.iam_lambda.role_arn

  environment_variables = merge(
    {
      MONITOR_TABLE      = module.dynamodb.table_names["monitors"]
      CHECK_RESULT_TABLE = module.dynamodb.table_names["check-results"]
      INCIDENT_TABLE     = module.dynamodb.table_names["incidents"]
    },
    var.aws_endpoint_url != null ? {
      AWS_ENDPOINT_URL = var.aws_endpoint_url
    } : {}
  )
}

resource "aws_cloudwatch_event_rule" "dispatcher_schedule" {
  name                = "monitor-dispatcher-${var.environment}"
  schedule_expression = "rate(1 minute)"
}

resource "aws_cloudwatch_event_target" "dispatcher" {
  rule = aws_cloudwatch_event_rule.dispatcher_schedule.name
  arn  = module.lambda_dispatcher.arn
}

resource "aws_lambda_permission" "allow_eventbridge_dispatcher" {
  statement_id  = "AllowEventBridgeInvoke"
  action        = "lambda:InvokeFunction"
  function_name = module.lambda_dispatcher.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.dispatcher_schedule.arn
}

resource "aws_lambda_event_source_mapping" "worker_sqs" {
  event_source_arn = module.check_queue.queue_arn
  function_name    = module.lambda_worker.arn
  batch_size       = 10
}
