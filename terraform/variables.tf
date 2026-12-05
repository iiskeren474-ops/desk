variable "aws_region" {
  description = "Primary AWS region"
  type        = string
  default     = "us-east-1"
}

variable "aws_account_id" {
  description = "12-digit AWS account ID"
  type        = string
}

variable "student_name" {
  description = "Participant identifier used for globally unique S3 bucket naming"
  type        = string
}

variable "resource_prefix" {
  description = "Mandatory resource prefix"
  type        = string
  default     = "karya"
}

variable "vpc_cidr" {
  type    = string
  default = "10.50.0.0/16"
}

variable "public_subnet_cidrs" {
  type    = list(string)
  default = ["10.50.1.0/24", "10.50.2.0/24"]
}

variable "private_subnet_cidrs" {
  type    = list(string)
  default = ["10.50.11.0/24", "10.50.12.0/24"]
}

variable "isolated_subnet_cidrs" {
  type    = list(string)
  default = ["10.50.21.0/24", "10.50.22.0/24"]
}

variable "availability_zones" {
  type    = list(string)
  default = ["us-east-1a", "us-east-1b"]
}

variable "db_name" {
  type    = string
  default = "karyadb"
}

variable "db_username" {
  type    = string
  default = "karyaadmin"
}

variable "db_password" {
  type      = string
  sensitive = true
  default   = "KaryaSecure2027!"
}

variable "session_secret_key" {
  type      = string
  sensitive = true
  default   = "KaryaSessionSigningKey2027!"
}

variable "eks_cluster_version" {
  type    = string
  default = "1.37"
}

variable "eks_node_instance_type" {
  type    = string
  default = "t3.medium"
}
