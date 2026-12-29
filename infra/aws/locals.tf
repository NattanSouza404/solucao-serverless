locals {
  default_tags = {
    Environment = var.environment
    Project     = local.project
  }

  project = "monitoring"

  common_environment_variables = merge(
    {
      INFRASTRUCTURE_PROVIDER = "AWS"
    },
    var.aws_endpoint_url != null ? {
      AWS_ENDPOINT_URL = var.aws_endpoint_url
    } : {}
  )

  lambdas = {
    api = {
      name    = "api"
      handler = "presentation.monitor_api.handler"

      environment_variables = merge(
        local.common_environment_variables,
        {
          MONITOR_TABLE      = module.dynamodb.table_names["monitors"]
          CHECK_RESULT_TABLE = module.dynamodb.table_names["check-results"]
          INCIDENT_TABLE     = module.dynamodb.table_names["incidents"]
          CHECK_QUEUE_URL    = module.check_queue.queue_url
        },
      )
    }

    dispatcher = {
      name    = "dispatcher"
      handler = "presentation.dispatcher.handler"

      environment_variables = merge(
        local.common_environment_variables,
        {
          MONITOR_TABLE   = module.dynamodb.table_names["monitors"]
          CHECK_QUEUE_URL = module.check_queue.queue_url
        },
      )
    }

    worker = {
      name    = "worker"
      handler = "presentation.worker.handler"

      environment_variables = merge(
        local.common_environment_variables,
        {
          MONITOR_TABLE      = module.dynamodb.table_names["monitors"]
          CHECK_RESULT_TABLE = module.dynamodb.table_names["check-results"]
          INCIDENT_TABLE     = module.dynamodb.table_names["incidents"]
        },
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
