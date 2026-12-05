# Module: eks (Build From Scratch)

Implement the Amazon EKS v1.37 cluster and Managed Node Group from scratch using AWS EKS's built-in EC2 node template (do not create a custom `aws_launch_template`).

## Resources to Implement

1. `aws_eks_cluster` (`karya-eks-cluster`)
   - `version`: `var.cluster_version` (`1.37`)
   - `role_arn`: `var.lab_role_arn`
   - `vpc_config`: `subnet_ids = var.private_subnet_ids`, `security_group_ids = [var.security_group_id]`, `endpoint_public_access = true`, `endpoint_private_access = true`
   - `access_config`: `authentication_mode = "API_AND_CONFIG_MAP"`, `bootstrap_cluster_creator_admin_permissions = true`

2. `aws_eks_node_group` (`karya-eks-nodes`)
   - `cluster_name`: `aws_eks_cluster.main.name`
   - `node_role_arn`: `var.lab_role_arn`
   - `subnet_ids`: `var.private_subnet_ids`
   - `instance_types`: `[var.node_instance_type]` (`t3.medium`)
   - `scaling_config`: `desired_size = 2`, `min_size = 2`, `max_size = 3`
   - Use the default AWS EKS managed EC2 node template (`launch_template` omitted). Remember after node creation to adjust EC2 instance IMDS hop limit to `2` via AWS CLI if pods time out querying IMDSv2.

3. `aws_security_group_rule` (ALB Direct Pod IP + RDS Access)
   - Allow TCP ports `3000`, `8080`, and `5000` on `aws_eks_cluster.main.vpc_config[0].cluster_security_group_id` strictly from `var.alb_security_group_id`.
   - Allow TCP port `5432` on `var.rds_security_group_id` strictly from `aws_eks_cluster.main.vpc_config[0].cluster_security_group_id`.

## Required Outputs
- `cluster_name`
- `cluster_endpoint`
- `cluster_security_group_id`
