# Module: database

Provisions the persistent and secret management layer:
- **Amazon RDS PostgreSQL 16**: `karya-rds-postgres` (`db.t3.micro`, isolated subnets, non-public).
- **Amazon DynamoDB**: `karya-sessions` (`sessionId` hash key, TTL `expiresAt`).
- **Amazon S3**: `karya-assets-<student_name>-2027` (AES256 encrypted, private).
- **AWS Secrets Manager**: `karya/app/credentials` storing DB connection fields and `session_secret_key`.
