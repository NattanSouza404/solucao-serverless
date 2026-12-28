locals {
  default_tags = {
    Environment = var.environment
    Project     = local.project
  }

  project = "monitoring"

  aws_endpoint_env = var.aws_endpoint_url != null ? {
    AWS_ENDPOINT_URL = var.aws_endpoint_url
  } : {}

  lambdas = {
    api = {
      name    = "api"
      handler = "presentation.monitor_api.handler"

      environment_variables = merge(
        {
          MONITOR_TABLE      = module.dynamodb.table_names["monitors"]
          CHECK_RESULT_TABLE = module.dynamodb.table_names["check-results"]
          INCIDENT_TABLE     = module.dynamodb.table_names["incidents"]
          CHECK_QUEUE_URL    = module.check_queue.queue_url
        },
        local.aws_endpoint_env
      )
    }

    dispatcher = {
      name    = "dispatcher"
      handler = "presentation.dispatcher.handler"

      environment_variables = merge(
        {
          MONITOR_TABLE   = module.dynamodb.table_names["monitors"]
          CHECK_QUEUE_URL = module.check_queue.queue_url
        },
        local.aws_endpoint_env
      )
    }

    worker = {
      name    = "worker"
      handler = "presentation.worker.handler"

      environment_variables = merge(
        {
          MONITOR_TABLE      = module.dynamodb.table_names["monitors"]
          CHECK_RESULT_TABLE = module.dynamodb.table_names["check-results"]
          INCIDENT_TABLE     = module.dynamodb.table_names["incidents"]
        },
        local.aws_endpoint_env
      )

      sqs_triggers = {
        checks = {
          queue_arn  = module.check_queue.queue_arn
          batch_size = 10
        }
      }
    }
  }

  tables = toset([
    "monitors",
    "check-results",
    "incidents"
  ])
}
