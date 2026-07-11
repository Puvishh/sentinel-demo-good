# Sentinel Demo Good Repository

Production-style microservice demonstrating secure containerization, Kubernetes configurations, and DevOps excellence for SentinelAI analysis.

## Service Endpoints
- `GET /health` - Liveness health check
- `GET /ready` - Readiness health check
- `POST /api/v1/auth/login` - User authentication and JWT issuance
- `GET /api/v1/users/me` - Authenticated user details
- `GET /metrics` - Prometheus metrics
- `GET /version` - Active version metadata

## Production Readiness Overview
- **Strict Security Contexts**: Services run under non-root user `appuser` (UID `10001`). Containers enforce `readOnlyRootFilesystem: true`, disable privilege escalation, and drop all Linux capabilities.
- **Microservice Isolation**: Explicit `NetworkPolicy` restricts ingress/egress.
- **Availability Guarantee**: Configured `HorizontalPodAutoscaler` and `PodDisruptionBudget`.
- **CI/CD Maturity**: CodeQL static security analysis, automated unit tests, Trivy Docker security scanning, and automated GitHub Releases.
