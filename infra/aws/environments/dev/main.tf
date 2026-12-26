module "monitoring" {
  source      = "../../modules/monitoring"
  environment = "dev"

  account_id       = "000000000000"
  aws_endpoint_url = local.ministack_endpoint
}