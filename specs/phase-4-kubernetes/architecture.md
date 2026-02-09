# Phase 4: Kubernetes Deployment - Architecture

## Kubernetes Architecture

```
┌─────────────────────────────────────────────────────────────────────────┐
│                          Kubernetes Cluster                              │
│                                                                          │
│  ┌────────────────────────────────────────────────────────────────────┐ │
│  │                        Ingress Controller                          │ │
│  │                     (NGINX Ingress Controller)                     │ │
│  │    ┌─────────────────────┐    ┌─────────────────────┐             │ │
│  │    │   /api/* → backend  │    │   /* → frontend    │             │ │
│  │    └──────────┬──────────┘    └──────────┬─────────┘             │ │
│  └───────────────┼──────────────────────────┼────────────────────────┘ │
│                  │                          │                           │
│  ┌───────────────┼──────────────────────────┼────────────────────────┐ │
│  │               │     Application Layer    │                        │ │
│  │               ▼                          ▼                        │ │
│  │  ┌─────────────────────┐    ┌─────────────────────┐              │ │
│  │  │   Backend Service   │    │  Frontend Service   │              │ │
│  │  │    (ClusterIP)      │    │    (ClusterIP)      │              │ │
│  │  └──────────┬──────────┘    └──────────┬─────────┘              │ │
│  │             │                          │                         │ │
│  │             ▼                          ▼                         │ │
│  │  ┌─────────────────────┐    ┌─────────────────────┐              │ │
│  │  │ Backend Deployment  │    │ Frontend Deployment │              │ │
│  │  │   ┌─────┐ ┌─────┐   │    │   ┌─────┐ ┌─────┐   │              │ │
│  │  │   │ Pod │ │ Pod │   │    │   │ Pod │ │ Pod │   │              │ │
│  │  │   └─────┘ └─────┘   │    │   └─────┘ └─────┘   │              │ │
│  │  └──────────┬──────────┘    └─────────────────────┘              │ │
│  │             │                                                     │ │
│  └─────────────┼─────────────────────────────────────────────────────┘ │
│                │                                                        │
│  ┌─────────────┼─────────────────────────────────────────────────────┐ │
│  │             │              Data Layer                             │ │
│  │             ▼                                                     │ │
│  │  ┌─────────────────────┐    ┌─────────────────────┐              │ │
│  │  │ PostgreSQL Service  │    │  PersistentVolume   │              │ │
│  │  │    (Headless)       │    │      Claim          │              │ │
│  │  └──────────┬──────────┘    └──────────┬─────────┘              │ │
│  │             │                          │                         │ │
│  │             ▼                          │                         │ │
│  │  ┌─────────────────────┐              │                         │ │
│  │  │ PostgreSQL          │◄─────────────┘                         │ │
│  │  │  StatefulSet        │                                        │ │
│  │  │   ┌─────────┐       │                                        │ │
│  │  │   │ Pod-0   │       │                                        │ │
│  │  │   └─────────┘       │                                        │ │
│  │  └─────────────────────┘                                        │ │
│  └──────────────────────────────────────────────────────────────────┘ │
│                                                                        │
│  ┌────────────────────────────────────────────────────────────────────┐│
│  │                      Configuration                                 ││
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐                ││
│  │  │ ConfigMap   │  │  Secret     │  │ ConfigMap   │                ││
│  │  │ (backend)   │  │ (db-creds)  │  │ (frontend)  │                ││
│  │  └─────────────┘  └─────────────┘  └─────────────┘                ││
│  └────────────────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────────────────┘
```

## Directory Structure

```
deploy/
├── docker/
│   ├── backend/
│   │   └── Dockerfile
│   ├── frontend/
│   │   ├── Dockerfile
│   │   └── nginx.conf
│   └── docker-compose.yml
├── k8s/
│   ├── base/
│   │   ├── namespace.yaml
│   │   ├── backend/
│   │   │   ├── deployment.yaml
│   │   │   ├── service.yaml
│   │   │   └── configmap.yaml
│   │   ├── frontend/
│   │   │   ├── deployment.yaml
│   │   │   ├── service.yaml
│   │   │   └── configmap.yaml
│   │   ├── database/
│   │   │   ├── statefulset.yaml
│   │   │   ├── service.yaml
│   │   │   ├── pvc.yaml
│   │   │   └── secret.yaml
│   │   └── ingress/
│   │       └── ingress.yaml
│   └── overlays/
│       ├── development/
│       │   └── kustomization.yaml
│       └── production/
│           └── kustomization.yaml
└── helm/
    └── todo-app/
        ├── Chart.yaml
        ├── values.yaml
        ├── values-production.yaml
        ├── templates/
        │   ├── _helpers.tpl
        │   ├── namespace.yaml
        │   ├── backend-deployment.yaml
        │   ├── backend-service.yaml
        │   ├── backend-configmap.yaml
        │   ├── frontend-deployment.yaml
        │   ├── frontend-service.yaml
        │   ├── frontend-configmap.yaml
        │   ├── database-statefulset.yaml
        │   ├── database-service.yaml
        │   ├── database-pvc.yaml
        │   ├── secrets.yaml
        │   ├── ingress.yaml
        │   └── hpa.yaml
        └── README.md
```

## Dockerfiles

### Backend Dockerfile

```dockerfile
# Build stage
FROM python:3.11-slim as builder

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --user -r requirements.txt

# Production stage
FROM python:3.11-slim

WORKDIR /app

# Create non-root user
RUN useradd --create-home --shell /bin/bash appuser

# Copy dependencies from builder
COPY --from=builder /root/.local /home/appuser/.local

# Copy application code
COPY --chown=appuser:appuser . .

# Set environment
ENV PATH=/home/appuser/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1

USER appuser

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Frontend Dockerfile

```dockerfile
# Build stage
FROM node:20-alpine as builder

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .
RUN npm run build

# Production stage
FROM nginx:alpine

# Copy built assets
COPY --from=builder /app/dist /usr/share/nginx/html

# Copy nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Copy entrypoint script for runtime env injection
COPY docker-entrypoint.sh /docker-entrypoint.sh
RUN chmod +x /docker-entrypoint.sh

EXPOSE 80

HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD wget --no-verbose --tries=1 --spider http://localhost:80/health || exit 1

ENTRYPOINT ["/docker-entrypoint.sh"]
CMD ["nginx", "-g", "daemon off;"]
```

## Resource Specifications

### Backend

```yaml
resources:
  requests:
    cpu: "100m"
    memory: "256Mi"
  limits:
    cpu: "500m"
    memory: "512Mi"
```

### Frontend

```yaml
resources:
  requests:
    cpu: "50m"
    memory: "64Mi"
  limits:
    cpu: "200m"
    memory: "128Mi"
```

### PostgreSQL

```yaml
resources:
  requests:
    cpu: "250m"
    memory: "512Mi"
  limits:
    cpu: "1000m"
    memory: "1Gi"
```

## Helm Values Schema

```yaml
# values.yaml
global:
  imageRegistry: ""
  imagePullSecrets: []

namespace: todo-app

backend:
  enabled: true
  replicaCount: 2
  image:
    repository: todo-backend
    tag: latest
    pullPolicy: IfNotPresent
  service:
    type: ClusterIP
    port: 8000
  resources: {}
  env:
    DATABASE_URL: ""
    JWT_SECRET: ""
    CLAUDE_API_KEY: ""

frontend:
  enabled: true
  replicaCount: 2
  image:
    repository: todo-frontend
    tag: latest
    pullPolicy: IfNotPresent
  service:
    type: ClusterIP
    port: 80
  resources: {}
  env:
    VITE_API_URL: ""

database:
  enabled: true
  image:
    repository: postgres
    tag: "15"
  auth:
    username: todo
    password: ""
    database: todos
  persistence:
    enabled: true
    size: 10Gi
    storageClass: ""
  resources: {}

ingress:
  enabled: true
  className: nginx
  annotations: {}
  hosts:
    - host: todo.local
      paths:
        - path: /api
          pathType: Prefix
          service: backend
        - path: /
          pathType: Prefix
          service: frontend
  tls: []

autoscaling:
  enabled: false
  minReplicas: 2
  maxReplicas: 10
  targetCPUUtilizationPercentage: 80
```

## Minikube Setup

```bash
# Start Minikube
minikube start --cpus 4 --memory 8192

# Enable addons
minikube addons enable ingress
minikube addons enable metrics-server

# Build images in Minikube's Docker
eval $(minikube docker-env)
docker build -t todo-backend:latest ./src/backend
docker build -t todo-frontend:latest ./src/frontend

# Deploy with Helm
helm install todo-app ./deploy/helm/todo-app

# Get Ingress IP
minikube ip
# Add to /etc/hosts: <ip> todo.local
```
