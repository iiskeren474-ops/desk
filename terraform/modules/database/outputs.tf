output "rds_endpoint" {
  value = aws_db_instance.postgres.address
}

output "dynamodb_table_name" {
  value = aws_dynamodb_table.sessions.name
}

output "s3_assets_bucket" {
  value = data.aws_s3_bucket.assets.bucket
}

output "secret_arn" {
  value = aws_secretsmanager_secret.app_credentials.arn
}

output "secret_name" {
  value = aws_secretsmanager_secret.app_credentials.name
}
