# Phase 5: Cloud-Native Architecture

This document describes the Phase 5 implementation of the Todo App, deploying it to DigitalOcean Kubernetes with production-grade cloud-native patterns.

## Overview

Phase 5 extends the application with:
- **DigitalOcean Kubernetes (DOKS)** deployment
- **Event-Driven Architecture** using NATS JetStream
- **Comprehensive Observability** (Prometheus, Grafana, Loki, Jaeger)
- **Production-grade Security** (TLS, network policies, secrets management)

## Architecture

```
                            Internet
                               │
                               ▼
┌─────────────────────────────────────────────────────────────────────┐
│                    DigitalOcean Load Balancer                        │
│                      (TLS Termination)                               │
└─────────────────────────────────┬───────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                  DigitalOcean Kubernetes (DOKS)                      │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                    NGINX Ingress Controller                   │  │
│  └──────────────────────────────┬───────────────────────────────┘  │
│                                 │                                    │
│  ┌──────────────────────────────┴───────────────────────────────┐  │
│  │                    Application Namespace                      │  │
│  │                                                               │  │
│  │  ┌─────────────┐     ┌─────────────┐     ┌──────────────┐   │  │
│  │  │  Frontend   │     │   Backend   │     │    NATS      │   │  │
│  │  │  (x3 pods)  │     │  (x3 pods)  │     │  JetStream   │   │  │
│  │  └─────────────┘     └──────┬──────┘     └──────┬───────┘   │  │
│  │                             │                    │            │  │
│  │                             │     ┌──────────────┘            │  │
│  │                             │     │                           │  │
│  │  ┌─────────────────────────┴─────┴───────────────────────┐  │  │
│  │  │              Event Consumer Workers                    │  │  │
│  │  │  ┌──────────────┐    ┌──────────────┐                 │  │  │
│  │  │  │ Notification │    │  Analytics   │                 │  │  │
│  │  │  │   Worker     │    │   Worker     │                 │  │  │
│  │  │  └──────────────┘    └──────────────┘                 │  │  │
│  │  └───────────────────────────────────────────────────────┘  │  │
│  └───────────────────────────────────────────────────────────────┘  │
│                                                                      │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                  Observability Namespace                      │  │
│  │  ┌──────────┐  ┌──────────┐  ┌──────┐  ┌──────────┐        │  │
│  │  │Prometheus│  │ Grafana  │  │ Loki │  │  Jaeger  │        │  │
│  │  └──────────┘  └──────────┘  └──────┘  └──────────┘        │  │
│  └──────────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────┐
│                 DigitalOcean Managed PostgreSQL                      │
│                      (Private Network)                               │
└─────────────────────────────────────────────────────────────────────┘
```

## Directory Structure

```
deploy/
├── digitalocean/
│   ├── terraform/           # Infrastructure as Code
│   │   ├── main.tf         # Main configuration
│   │   ├── variables.tf    # Input variables
│   │   ├── outputs.tf      # Output values
│   │   ├── kubernetes.tf   # DOKS cluster config
│   │   ├── database.tf     # Managed PostgreSQL
│   │   ├── networking.tf   # VPC and firewall
│   │   └── versions.tf     # Provider versions
│   └── scripts/
│       ├── setup-cluster.sh    # Full deployment script
│       └── destroy-cluster.sh  # Cleanup script
├── observability/
│   ├── prometheus/
│   │   ├── values.yaml     # Prometheus config
│   │   └── rules/
│   │       └── todo-alerts.yaml
│   ├── grafana/
│   │   ├── values.yaml     # Grafana config
│   │   └── dashboards/
│   │       └── todo-app.json
│   ├── loki/
│   │   └── values.yaml     # Loki config
│   └── jaeger/
│       └── values.yaml     # Jaeger config
├── messaging/
│   └── nats/
│       ├── values.yaml     # NATS config
│       └── streams.yaml    # JetStream streams
└── argocd/                  # GitOps (optional)
    ├── app-of-apps.yaml
    └── applications/
```

## Prerequisites

1. **DigitalOcean Account** with API token
2. **CLI Tools**:
   ```bash
   # Install doctl (DigitalOcean CLI)
   brew install doctl  # or snap install doctl

   # Install terraform
   brew install terraform

   # Install kubectl
   brew install kubectl

   # Install helm
   brew install helm
   ```

3. **Authenticate with DigitalOcean**:
   ```bash
   doctl auth init
   ```

## Quick Start

### 1. Configure Variables

```bash
cd deploy/digitalocean/terraform
cp terraform.tfvars.example terraform.tfvars
```

Edit `terraform.tfvars`:
```hcl
do_token       = "dop_v1_your_token_here"
region         = "nyc1"
environment    = "production"
domain         = "todo.example.com"
jwt_secret     = "your-secure-jwt-secret"
openai_api_key = "sk-proj-your-key"
```

### 2. Deploy Everything

```bash
cd deploy/digitalocean/scripts
./setup-cluster.sh
```

This script will:
1. Deploy DigitalOcean infrastructure (DOKS, PostgreSQL, VPC)
2. Install NGINX Ingress and cert-manager
3. Install observability stack (Prometheus, Grafana, Loki, Jaeger)
4. Install NATS JetStream
5. Deploy the Todo application

### 3. Configure DNS

After deployment, get the Load Balancer IP:
```bash
kubectl get svc -n ingress-nginx ingress-nginx-controller -o jsonpath='{.status.loadBalancer.ingress[0].ip}'
```

Configure DNS A records:
- `todo.example.com` → Load Balancer IP
- `grafana.todo.example.com` → Load Balancer IP
- `jaeger.todo.example.com` → Load Balancer IP

## Event-Driven Architecture

### Event Types

| Event | Trigger | Consumers |
|-------|---------|-----------|
| `todo.created` | New todo created | Notifications, Analytics |
| `todo.updated` | Todo modified | Analytics |
| `todo.completed` | Todo marked done | Notifications, Analytics |
| `todo.deleted` | Todo removed | Analytics |

### Event Schema (CloudEvents)

```json
{
  "specversion": "1.0",
  "type": "com.todoapp.todo.created",
  "source": "/api/tasks",
  "id": "uuid",
  "time": "2024-01-15T10:30:00Z",
  "data": {
    "todo_id": "uuid",
    "user_id": "uuid",
    "title": "Complete project",
    "is_completed": false
  }
}
```

### NATS Streams

- **todo-events**: All todo-related events (7-day retention)
- **user-events**: User registration events (30-day retention)

## Observability

### Prometheus Metrics

Application metrics exposed at `/metrics`:
- `todo_app_todos_created_total` - Total todos created
- `todo_app_todos_completed_total` - Total todos completed
- `todo_app_request_latency_seconds` - Request latency histogram
- `http_requests_total` - HTTP request counter

### Grafana Dashboards

Access Grafana at `https://grafana.todo.example.com`:
- **Todo App Overview** - Key metrics and SLOs
- **Infrastructure** - CPU, memory, pod health
- **Business Metrics** - Todo creation/completion rates

### Loki Logs

Query logs in Grafana using LogQL:
```
{namespace="todo-app"} |= "error"
{namespace="todo-app", app="backend"} | json | level="error"
```

### Jaeger Tracing

Access Jaeger at `https://jaeger.todo.example.com` to:
- View distributed traces across services
- Analyze request latency
- Debug performance issues

## Alert Rules

| Alert | Severity | Condition |
|-------|----------|-----------|
| `TodoAppHighErrorRate` | Critical | Error rate > 5% for 5 minutes |
| `TodoAppHighLatency` | Warning | p99 latency > 500ms for 5 minutes |
| `TodoAppPodRestarting` | Warning | Pod restarted > 3 times in 1 hour |
| `NATSConnectionDown` | Critical | No NATS connections |
| `TodoAppSLOBreach` | Critical | Availability < 99.9% for 10 minutes |

## Security

### TLS Certificates
- Automatic certificate provisioning via cert-manager
- Let's Encrypt production certificates
- Auto-renewal before expiry

### Network Policies
- Ingress allowed only from NGINX Ingress
- Pod-to-pod communication restricted
- Egress limited to required services

### Secrets Management
- Kubernetes secrets for sensitive data
- External Secrets Operator support (optional)
- Secret rotation capability

## Scaling

### Horizontal Pod Autoscaler

```yaml
autoscaling:
  enabled: true
  minReplicas: 3
  maxReplicas: 10
  targetCPUUtilizationPercentage: 70
```

### Node Auto-scaling

DOKS automatically scales nodes based on pod resource requests.

## Cost Estimates

| Resource | Size | Monthly Cost |
|----------|------|--------------|
| DOKS Cluster (3 nodes) | s-2vcpu-4gb | ~$72 |
| Managed PostgreSQL | db-s-1vcpu-1gb | ~$15 |
| Load Balancer | Standard | ~$12 |
| Block Storage (50GB) | Standard | ~$5 |
| **Total** | | **~$104/month** |

## Cleanup

To destroy all resources:
```bash
cd deploy/digitalocean/scripts
./destroy-cluster.sh --confirm
```

## Troubleshooting

### Check Pod Status
```bash
kubectl get pods -n todo-app
kubectl describe pod <pod-name> -n todo-app
kubectl logs <pod-name> -n todo-app
```

### Check NATS Status
```bash
kubectl exec -it nats-0 -n todo-app -- nats stream list
kubectl exec -it nats-0 -n todo-app -- nats consumer list todo-events
```

### Check Database Connection
```bash
kubectl exec -it deployment/backend -n todo-app -- python -c "from app.db.session import engine; print(engine.url)"
```

### View Prometheus Targets
```bash
kubectl port-forward svc/prometheus-server -n observability 9090:80
# Open http://localhost:9090/targets
```

## Next Steps

After Phase 5 deployment:
1. Configure custom domain and DNS
2. Set up alerting channels (Slack, PagerDuty)
3. Configure backup retention policies
4. Implement CI/CD pipeline for automated deployments
5. Set up staging environment
