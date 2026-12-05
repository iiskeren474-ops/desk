# Kubernetes Manifests (Write From Scratch)

Write your standard Kubernetes YAML manifests directly inside this `k8s/` directory based on the official module specifications:

1. Namespace `karya-app`.
2. Kubernetes Secret `karya-app-secret` providing `AWS_REGION`, `SECRET_NAME` (`karya/app/credentials`), `DYNAMODB_TABLE` (`karya-sessions`), `S3_BUCKET`, and `SESSION_SECRET_KEY`.
3. `Deployment` and `ClusterIP` `Service` manifests for all three microservices (`karya-frontend` `:3000`, `karya-api` `:8080`, `karya-finance` `:5000`), wiring `envFrom` to `karya-app-secret` for backend services and HTTP health probes (`/health`, `/api/health`, `/finance/health`).
