# Module: security

Enforces cascading least-privilege Security Groups across all tiers:
- `karya-alb-sg`: Accepts HTTP `80` from `0.0.0.0/0`.
- `karya-eks-sg`: Accepts Pod traffic on ports `3000`, `8080`, and `5000` strictly from `karya-alb-sg` (never `0.0.0.0/0`).
- `karya-rds-sg`: Accepts PostgreSQL port `5432` strictly from EKS (`karya-eks-sg` and the EKS cluster primary security group).
