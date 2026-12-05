provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = "KaryaDesk-LKS2027"
      Environment = "production"
      ManagedBy   = "Terraform"
    }
  }
}

locals {
  lab_role_arn = "arn:aws:iam::${var.aws_account_id}:role/LabRole"
}

module "vpc" {
  source = "./modules/vpc"

  resource_prefix       = var.resource_prefix
  vpc_cidr              = var.vpc_cidr
  public_subnet_cidrs   = var.public_subnet_cidrs
  private_subnet_cidrs  = var.private_subnet_cidrs
  isolated_subnet_cidrs = var.isolated_subnet_cidrs
  availability_zones    = var.availability_zones
}

module "security" {
  source = "./modules/security"

  resource_prefix = var.resource_prefix
  vpc_id          = module.vpc.vpc_id
}

module "alb" {
  source = "./modules/alb"

  resource_prefix   = var.resource_prefix
  vpc_id            = module.vpc.vpc_id
  public_subnet_ids = module.vpc.public_subnet_ids
  security_group_id = module.security.sg_alb_id
}

module "ecr" {
  source = "./modules/ecr"

  resource_prefix = var.resource_prefix
}

module "database" {
  source = "./modules/database"

  resource_prefix     = var.resource_prefix
  student_name        = var.student_name
  isolated_subnet_ids = module.vpc.isolated_subnet_ids
  security_group_id   = module.security.sg_rds_id
  db_name             = var.db_name
  db_username         = var.db_username
  db_password         = var.db_password
  session_secret_key  = var.session_secret_key
}

# TODO: Wire module "eks" (./modules/eks) after implementing modules/eks/main.tf and outputs.tf.
# Required arguments: resource_prefix, vpc_id, private_subnet_ids, security_group_id,
# alb_security_group_id, rds_security_group_id, cluster_version, node_instance_type, lab_role_arn.
