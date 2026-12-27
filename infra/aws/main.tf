module "dynamodb" {
  source      = "./modules/dynamodb"
  environment = var.environment

  tables = local.tables
  tags   = local.default_tags
}

module "check_queue" {
  source     = "./modules/sqs"
  queue_name = "${local.project}-checks-${var.environment}"
}

module "iam_lambda" {
  source    = "./modules/iam"
  role_name = "${local.project}-lambda-role-${var.environment}"

  environment = var.environment
  queue_arn   = module.check_queue.queue_arn
  account_id  = var.account_id
}

module "lambda" {
  source   = "./modules/lambda"
  for_each = local.lambdas

  function_name = "${local.project}-${each.value.name}-${var.environment}"
  handler       = each.value.handler
  environment   = var.environment
  role_arn      = module.iam_lambda.role_arn

  environment_variables = each.value.environment_variables
  
  sqs_triggers = {
    checks = {
      queue_arn  = module.check_queue.queue_arn
      batch_size = 10
    }
  }
}

module "api_gateway" {
  source = "./modules/api_gateway"

  environment          = var.environment
  stage_name           = var.environment
  lambda_function_name = module.lambda["api"].function_name
  lambda_invoke_arn    = module.lambda["api"].invoke_arn
}

module "dispatcher_schedule" {
  source = "./modules/eventbridge_schedule"

  name                 = "${local.project}-dispatcher-${var.environment}"
  schedule_expression  = "rate(1 minute)"
  lambda_function_name = module.lambda["dispatcher"].function_name
  lambda_arn           = module.lambda["dispatcher"].arn
}
