variable "resource_prefix" { type = string }
variable "student_name" { type = string }
variable "isolated_subnet_ids" { type = list(string) }
variable "security_group_id" { type = string }
variable "db_name" { type = string }
variable "db_username" { type = string }
variable "db_password" {
  type      = string
  sensitive = true
}
variable "session_secret_key" {
  type      = string
  sensitive = true
}
