# Module: alb

Creates internet-facing `karya-alb` with three Direct-IP (`target_type = "ip"`) target groups targeting EKS VPC CNI Pod IPs:
- `karya-tg-frontend` (ip, port `3000`, health check `/health`, default `/*`)
- `karya-tg-api` (ip, port `8080`, health check `/api/health`, rule `/api/*`)
- `karya-tg-finance` (ip, port `5000`, health check `/finance/health`, rule `/finance/*`)
