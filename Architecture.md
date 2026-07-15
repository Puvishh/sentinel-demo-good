# Architectural Design Document

## System Context
The `sentinel-demo-service` is a microservice built with FastAPI. It handles light API requests, exposes operational telemetry, and integrates with standard observability agents (Prometheus, Datadog).

```mermaid
graph TD
    User[Client / Browser] --> Ingress[Kubernetes Ingress]
    Ingress --> Service[Kubernetes Service]
    Service --> Pods[FastAPI Pods]
    Pods --> Prometheus[Prometheus Scraper]
```

## Security Design
1. **Network Boundary**: Restricted through network policies preventing lateral namespace traversal.
2. **Container Boundary**: Enforces secure Unix users and dropped privileges.
3. **RBAC**: Employs isolated ServiceAccount with zero root ClusterRole bindings.
