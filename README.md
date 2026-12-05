# KaryaDesk - Internal Expense & Document Platform

**LKS Cloud Computing Selection Module (v3) | Region: `us-east-1` | Standard: Full Terraform + EKS v1.37 + Direct Pod IP + GitHub Actions**

---

## Overview

KaryaDesk is a three-microservice enterprise expense claim and receipt portal hosted completely on **Amazon EKS (v1.37)** and provisioned with modular **Terraform**:
- **Frontend (`karya-frontend` `:3000`)**: Staff sign-in workspace, expense claim submission, and finance review ledger.
- **Core API (`karya-api` `:8080`)**: Authenticates employee sessions stored in **Amazon DynamoDB** (`karya-sessions` with TTL) using HMAC keys fetched from **AWS Secrets Manager** (`karya/app/credentials`), and archives uploaded receipts in **Amazon S3** (`karya-assets-<student_name>-2027`).
- **Finance Service (`karya-finance` `:5000`)**: Persists and tracks reimbursement claims in isolated **Amazon RDS PostgreSQL 16** over SSL using credentials loaded from **AWS Secrets Manager**.
- **Edge & Automation**: Internet-facing **Application Load Balancer** (`karya-alb`) with `target_type = "ip"` Direct VPC CNI Pod IP routing (`/*`, `/api/*`, `/finance/*`), **Amazon ECR** image scanning, and **GitHub Actions CI/CD**.

---

## Repository

- Starter Repository: `https://github.com/louxer-crakers/KaryaDesk.git` (`git@github.com:louxer-crakers/KaryaDesk.git`)

## Repository Layout

```text
KaryaDesk/
├── .github/
│   ├── SETUP.md
│   └── workflows/
│       ├── infra.yml                # Terraform format, validate & plan pipeline
│       └── deploy.yml               # Test, ECR build & EKS deployment pipeline
├── app/
│   ├── api/                         # EKS Auth & Receipt API (:8080) -> Secrets Manager, DynamoDB, S3
│   ├── finance/                     # EKS Claims & Ledger API (:5000) -> RDS PostgreSQL
│   └── frontend/                    # EKS Web Application (:3000)
├── docker/
│   ├── Dockerfile.api
│   ├── Dockerfile.finance
│   └── Dockerfile.frontend
├── k8s/
│   └── README.md                    # Write all Kubernetes manifests here from scratch
├── terraform/
│   ├── backend.tf                   # S3 remote state backend configuration
│   ├── main.tf                      # Root composition (wire modules/eks here)
│   ├── variables.tf
│   ├── outputs.tf
│   ├── terraform.tfvars.example
│   └── modules/
│       ├── vpc/                     # Diagnose CIDR, NAT & route table anomalies
│       ├── security/                # Least-privilege security group rules
│       ├── alb/                     # ALB & IP-mode target groups
│       ├── ecr/                     # Private ECR registries (fix scan & add finance)
│       ├── database/                # RDS PostgreSQL 16, DynamoDB, S3, Secrets Manager
│       └── eks/                     # Build from scratch using default EC2 node template
├── tests/
│   └── test_e2e.py
└── docker-compose.yml
```

---

## Quick Operational Commands

### 1. Local Application Testing
```bash
docker compose up -d --build
curl http://localhost:8080/api/health
curl http://localhost:5000/finance/health
```

### 2. S3 Pre-Creation & Terraform Deployment
```bash
# Pre-create S3 state bucket and asset bucket beforehand
# (AWS Academy SCP denies s3:GetBucketObjectLockConfiguration on resource aws_s3_bucket):
aws s3 mb s3://karya-tfstate-<yourname>-<acct8> --region us-east-1
aws s3api put-bucket-versioning --bucket karya-tfstate-<yourname>-<acct8> --versioning-configuration Status=Enabled
aws s3api create-bucket --bucket karya-assets-<yourname>-2027 --region us-east-1

cd terraform
cp terraform.tfvars.example terraform.tfvars
# Update aws_account_id, student_name, backend.tf, fix anomalies, and implement/wire modules/eks
terraform init
terraform validate
terraform plan
terraform apply
```

### 3. EKS Access, Node IMDS & From-Scratch Kubernetes
```bash
aws eks update-kubeconfig --name karya-eks-cluster --region us-east-1
# Inspect node IMDS hop limit and raise to 2 via aws ec2 modify-instance-metadata-options if pods time out reading LabRole credentials
kubectl apply -f k8s/
```

### 4. End-to-End Verification
```bash
export ALB_URL="http://$(cd terraform && terraform output -raw alb_dns_name)"
python tests/test_e2e.py
```

---

## Rules
1. All AWS resources must use the `karya-` prefix and be managed via Terraform (except the two pre-created S3 buckets).
2. Author `terraform/modules/eks/` and all `k8s/*.yaml` manifests completely from scratch.
3. Inspect every starter module and application file carefully and read the official module PDF for full specifications.
