output "table_names" {
  value = {
    for name, table in aws_dynamodb_table.this :
    name => table.name
  }
}