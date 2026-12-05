output "vpc_id" {
  value = module.vpc.vpc_id
}

output "alb_dns_name" {
  value = module.alb.alb_dns_name
}

# TODO: Uncomment after wiring module "eks" in main.tf
# output "eks_cluster_name" {
#   value = module.eks.cluster_name
# }

output "rds_endpoint" {
  value = module.database.rds_endpoint
}

output "dynamodb_table_name" {
  value = module.database.dynamodb_table_name
}

output "s3_assets_bucket" {
  value = module.database.s3_assets_bucket
}

output "secrets_manager_name" {
  value = module.database.secret_name
}

output "ecr_repositories" {
  value = {
    frontend = module.ecr.repo_frontend_url
    api      = module.ecr.repo_api_url
    # TODO: Expose finance ECR repository output after adding it to modules/ecr
  }
}
