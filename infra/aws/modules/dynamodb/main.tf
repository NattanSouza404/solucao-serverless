resource "aws_dynamodb_table" "this" {
  for_each = var.tables

  name         = "${each.key}-${var.environment}"
  billing_mode = "PAY_PER_REQUEST"

  hash_key = "id"

  attribute {
    name = "id"
    type = "S"
  }

  tags = var.tags
}
