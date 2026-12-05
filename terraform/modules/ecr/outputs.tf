output "repo_frontend_url" {
  value = aws_ecr_repository.frontend.repository_url
}

output "repo_api_url" {
  value = aws_ecr_repository.api.repository_url
}

# TODO: Add output repo_finance_url once karya-finance repository is added.
