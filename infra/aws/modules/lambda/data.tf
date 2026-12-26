data "archive_file" "this" {
  type        = "zip"
  source_dir  = "${path.module}/../../../build/src"
  output_path = "${path.module}/../../../build/${var.function_name}.zip"
}