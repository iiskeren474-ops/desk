resource "aws_db_subnet_group" "main" {
  name       = "${var.resource_prefix}-db-subnet-group"
  subnet_ids = var.isolated_subnet_ids

  tags = {
    Name = "${var.resource_prefix}-db-subnet-group"
  }
}

resource "aws_db_instance" "postgres" {
  identifier              = "${var.resource_prefix}-rds-postgres"
  engine                  = "mysql"
  engine_version          = "16"
  instance_class          = "db.t3.micro"
  allocated_storage       = 20
  storage_type            = "gp2"
  storage_encrypted       = false
  db_name                 = var.db_name
  username                = var.db_username
  password                = var.db_password
  db_subnet_group_name    = aws_db_subnet_group.main.name
  vpc_security_group_ids  = [var.security_group_id]
  publicly_accessible     = true
  skip_final_snapshot     = true
  backup_retention_period = 0

  tags = {
    Name = "${var.resource_prefix}-rds-postgres"
  }
}

resource "aws_dynamodb_table" "sessions" {
  name         = "${var.resource_prefix}-sessions"
  billing_mode = "PAY_PER_REQUEST"
  hash_key     = "id"

  attribute {
    name = "id"
    type = "S"
  }

  tags = {
    Name = "${var.resource_prefix}-sessions"
  }
}

# AWS Academy Learner Lab SCP denies s3:GetBucketObjectLockConfiguration,
# which blocks resource "aws_s3_bucket" refresh/read. Create the empty bucket
# once via AWS CLI beforehand, then manage versioning, encryption, and PAB here.
data "aws_s3_bucket" "assets" {
  bucket = "${var.resource_prefix}-assets-${var.student_name}-2027"
}

resource "aws_s3_bucket_versioning" "assets" {
  bucket = data.aws_s3_bucket.assets.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "assets" {
  bucket = data.aws_s3_bucket.assets.id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_public_access_block" "assets" {
  bucket                  = data.aws_s3_bucket.assets.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_secretsmanager_secret" "app_credentials" {
  name                    = "${var.resource_prefix}/app/credentials"
  description             = "RDS credentials and session signing secret for KaryaDesk"
  recovery_window_in_days = 0

  tags = {
    Name = "${var.resource_prefix}-app-credentials"
  }
}

resource "aws_secretsmanager_secret_version" "app_credentials" {
  secret_id = aws_secretsmanager_secret.app_credentials.id
  secret_string = jsonencode({
    db_host            = aws_db_instance.postgres.address
    db_port            = tostring(aws_db_instance.postgres.port)
    db_name            = var.db_name
    db_user            = var.db_username
    db_password        = var.db_password
    session_secret_key = var.session_secret_key
    dynamodb_table     = aws_dynamodb_table.sessions.name
    s3_bucket          = data.aws_s3_bucket.assets.bucket
  })
}
