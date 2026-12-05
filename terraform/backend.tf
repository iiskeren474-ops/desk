terraform {
  required_version = ">= 1.8.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }

  # Configure your manually created S3 state bucket before running terraform init:
  # backend "s3" {
  #   bucket  = "karya-tfstate-<yourname>-<last8-account-id>"
  #   key     = "karya/terraform.tfstate"
  #   region  = "us-east-1"
  #   encrypt = true
  # }
}
