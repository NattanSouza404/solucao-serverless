variable "environment" {
  description = "Environment name"
  type        = string
}

variable "tables" {
  type = set(string)
}

variable "tags" {
  type    = map(string)
  default = {}
}