# Deployment Instructions

## Locally with Docker Compose
```bash
docker compose up --build
```
Access the application endpoints at `http://localhost:8000`.

## Kubernetes Installation
1. Apply namespace resources:
   ```bash
   kubectl apply -f k8s/namespace.yaml
   ```
2. Deploy secrets and config maps:
   ```bash
   kubectl apply -f k8s/secret.yaml -f k8s/configmap.yaml
   ```
3. Deploy resources and configs:
   ```bash
   kubectl apply -f k8s/
   ```
