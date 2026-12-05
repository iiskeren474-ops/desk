resource "aws_ecr_repository" "frontend" {
  name                 = "${var.resource_prefix}-frontend"
  image_tag_mutability = "MUTABLE"
  force_delete         = true

  image_scanning_configuration {
    scan_on_push = false
  }
}

resource "aws_ecr_repository" "api" {
  name                 = "${var.resource_prefix}-api"
  image_tag_mutability = "MUTABLE"
  force_delete         = true

  image_scanning_configuration {
    scan_on_push = false
  }
}

# TODO: Add private ECR repository for karya-finance with scan_on_push enabled.
