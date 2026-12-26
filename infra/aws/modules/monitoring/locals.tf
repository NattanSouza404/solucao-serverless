locals {
  default_tags = {
    Environment = var.environment
    Project     = "monitoring"
  }

  tables = toset([
    "monitors",
    "check-results",
    "incidents"
  ])
}

