# Phase 5: Cloud-Native Architecture - Architecture

## Cloud Architecture

```
┌─────────────────────────────────────────────────────────────────────────────┐
│                              Internet                                        │
└─────────────────────────────────┬───────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                     DigitalOcean Load Balancer                               │
│                        (TLS Termination)                                     │
└─────────────────────────────────┬───────────────────────────────────────────┘
                                  │
                                  ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    DigitalOcean Kubernetes (DOKS)                            │
│                                                                              │
│  ┌────────────────────────────────────────────────────────────────────────┐ │
│  │                      NGINX Ingress Controller                          │ │
│  └────────────────────────────────┬───────────────────────────────────────┘ │
│                                   │                                          │
│  ┌────────────────────────────────┼───────────────────────────────────────┐ │
│  │                    Application Namespace                               │ │
│  │                                │                                       │ │
│  │    ┌───────────────────────────┼───────────────────────────────┐      │ │
│  │    │                           ▼                               │      │ │
│  │    │  ┌─────────────────┐  ┌─────────────────┐               │      │ │
│  │    │  │ Frontend (Nginx)│  │  Backend (API) │               │      │ │
│  │    │  │   Deployment    │  │   Deployment   │               │      │ │
│  │    │  │  [Pod] [Pod]    │  │  [Pod] [Pod]   │               │      │ │
│  │    │  └─────────────────┘  └────────┬────────┘               │      │ │
│  │    │                                │                         │      │ │
│  │    └────────────────────────────────┼─────────────────────────┘      │ │
│  │                                     │                                 │ │
│  │    ┌────────────────────────────────┼─────────────────────────┐      │ │
│  │    │              Event-Driven Layer│                         │      │ │
│  │    │                                ▼                         │      │ │
│  │    │    ┌─────────────────────────────────────────────┐      │      │ │
│  │    │    │              NATS JetStream                 │      │      │ │
│  │    │    │         (Message Broker Cluster)            │      │      │ │
│  │    │    └─────────────────────┬───────────────────────┘      │      │ │
│  │    │                          │                               │      │ │
│  │    │    ┌─────────────────────┼───────────────────────┐      │      │ │
│  │    │    │                     ▼                       │      │      │ │
│  │    │    │  ┌──────────┐  ┌──────────┐  ┌──────────┐  │      │      │ │
│  │    │    │  │Notifier  │  │Analytics │  │Scheduler │  │      │      │ │
│  │    │    │  │ Worker   │  │ Worker   │  │ Worker   │  │      │      │ │
│  │    │    │  └──────────┘  └──────────┘  └──────────┘  │      │      │ │
│  │    │    └─────────────────────────────────────────────┘      │      │ │
│  │    └──────────────────────────────────────────────────────────┘      │ │
│  └──────────────────────────────────────────────────────────────────────┘ │
│                                                                            │
│  ┌──────────────────────────────────────────────────────────────────────┐ │
│  │                      Observability Namespace                         │ │
│  │  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌──────────────────────┐ │ │
│  │  │Prometheus│  │  Grafana │  │   Loki   │  │   Jaeger / Tempo     │ │ │
│  │  │          │  │          │  │          │  │                      │ │ │
│  │  └──────────┘  └──────────┘  └──────────┘  └──────────────────────┘ │ │
│  └──────────────────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────┘
                                   │
                                   ▼
┌─────────────────────────────────────────────────────────────────────────────┐
│                    DigitalOcean Managed PostgreSQL                           │
│                        (Private Network)                                     │
│                     [Primary] ──── [Standby]                                │
└─────────────────────────────────────────────────────────────────────────────┘
```

## Directory Structure

```
deploy/
├── digitalocean/
│   ├── terraform/                    # Infrastructure as Code
│   │   ├── main.tf
│   │   ├── variables.tf
│   │   ├── outputs.tf
│   │   ├── kubernetes.tf
│   │   ├── database.tf
│   │   └── networking.tf
│   └── scripts/
│       ├── setup-cluster.sh
│       └── destroy-cluster.sh
├── helm/
│   └── todo-app/
│       ├── values-production.yaml    # Production overrides
│       └── values-digitalocean.yaml  # DO-specific values
├── observability/
│   ├── prometheus/
│   │   ├── values.yaml
│   │   └── rules/
│   │       └── todo-alerts.yaml
│   ├── grafana/
│   │   ├── values.yaml
│   │   └── dashboards/
│   │       ├── todo-app.json
│   │       └── infrastructure.json
│   ├── loki/
│   │   └── values.yaml
│   └── jaeger/
│       └── values.yaml
├── messaging/
│   └── nats/
│       └── values.yaml
└── argocd/                           # GitOps (optional)
    ├── app-of-apps.yaml
    └── applications/
        ├── todo-app.yaml
        └── observability.yaml
```

## Event Schema (CloudEvents)

```json
{
  "specversion": "1.0",
  "type": "com.todoapp.todo.created",
  "source": "/api/todos",
  "id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "time": "2024-01-15T10:30:00Z",
  "datacontenttype": "application/json",
  "data": {
    "todo_id": 123,
    "user_id": 456,
    "title": "Complete project",
    "priority": "high",
    "due_date": "2024-01-20T00:00:00Z"
  }
}
```

## Event Flow

```
┌──────────┐      ┌──────────┐      ┌──────────────────────┐
│ Backend  │──────│  NATS    │──────│  Consumer Workers    │
│   API    │ pub  │ JetStream│ sub  │  ┌────────────────┐  │
└──────────┘      └──────────┘      │  │ Notification   │  │
                                    │  │   Worker       │  │
                                    │  └────────────────┘  │
                                    │  ┌────────────────┐  │
                                    │  │  Analytics     │  │
                                    │  │   Worker       │  │
                                    │  └────────────────┘  │
                                    └──────────────────────┘
```

## Observability Configuration

### Prometheus Metrics

```python
# Application metrics to expose
from prometheus_client import Counter, Histogram

TODOS_CREATED = Counter(
    'todo_app_todos_created_total',
    'Total todos created',
    ['priority', 'has_due_date']
)

TODOS_COMPLETED = Counter(
    'todo_app_todos_completed_total',
    'Total todos completed',
    ['was_overdue']
)

REQUEST_LATENCY = Histogram(
    'todo_app_request_latency_seconds',
    'Request latency in seconds',
    ['method', 'endpoint', 'status_code'],
    buckets=[.01, .025, .05, .1, .25, .5, 1, 2.5, 5, 10]
)
```

### Grafana Dashboard Panels

1. **Overview Row**
   - Total Todos (gauge)
   - Completion Rate (gauge)
   - Active Users (stat)
   - Error Rate (stat)

2. **Performance Row**
   - Request Latency (heatmap)
   - Requests per Second (graph)
   - Error Rate over Time (graph)

3. **Business Metrics Row**
   - Todos Created per Hour (graph)
   - Todos by Priority (pie chart)
   - Overdue Todos (stat)

4. **Infrastructure Row**
   - CPU Usage (graph)
   - Memory Usage (graph)
   - Pod Count (graph)

### Alert Rules

```yaml
groups:
  - name: todo-app
    rules:
      - alert: HighErrorRate
        expr: |
          sum(rate(http_requests_total{status=~"5.."}[5m]))
          / sum(rate(http_requests_total[5m])) > 0.05
        for: 5m
        labels:
          severity: critical
        annotations:
          summary: "High error rate detected"
          description: "Error rate is above 5% for 5 minutes"

      - alert: HighLatency
        expr: |
          histogram_quantile(0.99,
            sum(rate(http_request_duration_seconds_bucket[5m])) by (le)
          ) > 0.5
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High latency detected"

      - alert: DatabaseConnectionIssues
        expr: pg_up == 0
        for: 1m
        labels:
          severity: critical
```

## DigitalOcean Resources

### Terraform Configuration

```hcl
# Kubernetes Cluster
resource "digitalocean_kubernetes_cluster" "todo" {
  name    = "todo-app-cluster"
  region  = "nyc1"
  version = "1.28.2-do.0"

  node_pool {
    name       = "default"
    size       = "s-2vcpu-4gb"
    auto_scale = true
    min_nodes  = 2
    max_nodes  = 5
  }
}

# Managed PostgreSQL
resource "digitalocean_database_cluster" "postgres" {
  name       = "todo-app-db"
  engine     = "pg"
  version    = "15"
  size       = "db-s-1vcpu-1gb"
  region     = "nyc1"
  node_count = 1

  private_network_uuid = digitalocean_vpc.main.id
}

# VPC for private networking
resource "digitalocean_vpc" "main" {
  name   = "todo-app-vpc"
  region = "nyc1"
}
```

## Production Helm Values

```yaml
# values-production.yaml
global:
  environment: production

backend:
  replicaCount: 3
  resources:
    requests:
      cpu: "200m"
      memory: "512Mi"
    limits:
      cpu: "1000m"
      memory: "1Gi"
  autoscaling:
    enabled: true
    minReplicas: 3
    maxReplicas: 10

frontend:
  replicaCount: 2
  resources:
    requests:
      cpu: "100m"
      memory: "128Mi"

database:
  enabled: false  # Using managed PostgreSQL
  external:
    host: "private-db-cluster.db.ondigitalocean.com"
    port: 25060
    ssl: true

messaging:
  nats:
    enabled: true
    replicas: 3
    jetstream:
      enabled: true
      memoryStore: true
      fileStore:
        enabled: true
        size: 10Gi

observability:
  prometheus:
    enabled: true
  grafana:
    enabled: true
    adminPassword: "" # From secret
  loki:
    enabled: true
  jaeger:
    enabled: true

ingress:
  enabled: true
  className: nginx
  annotations:
    cert-manager.io/cluster-issuer: letsencrypt-prod
  hosts:
    - host: todo.example.com
  tls:
    - secretName: todo-tls
      hosts:
        - todo.example.com
```
