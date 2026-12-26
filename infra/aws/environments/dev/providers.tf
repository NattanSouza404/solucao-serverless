provider "aws" {
  region = "us-east-1"

  access_key = "localdev"
  secret_key = "localdev"

  skip_credentials_validation = true
  skip_metadata_api_check     = true
  skip_requesting_account_id  = true

  endpoints {
    dynamodb   = local.ministack_endpoint
    sqs        = local.ministack_endpoint
    s3         = local.ministack_endpoint
    lambda     = local.ministack_endpoint
    apigateway = local.ministack_endpoint
    sts        = local.ministack_endpoint
    iam        = local.ministack_endpoint
    events     = local.ministack_endpoint
  }
}