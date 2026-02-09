# Phase 4: Kubernetes Deployment - Complete Guide

## Overview

Phase 4 implements local Kubernetes deployment using Minikube with Helm charts and AIOps tools integration.

**Status**: ✅ Complete and ready for deployment

---

## Quick Start

### Option 1: Automated Deployment (Recommended)

```bash
# One-command deployment
./deploy.sh
```

This script will:
- ✅ Check prerequisites (minikube, kubectl, helm, docker)
- ✅ Start Minikube cluster
- ✅ Build Docker images
- ✅ Deploy using Helm
- ✅ Configure /etc/hosts
- ✅ Run health checks

**Access**: http://todo.local

### Option 2: Manual Deployment

See `KUBERNETES-SETUP.md` for detailed step-by-step instructions.

---

## Project Structure

```
todo-app/
├── k8s/                          # Kubernetes manifests
│   └── base/                     # Base configuration
│       ├── namespace.yaml        # Namespace definition
│       ├── configmap.yaml        # Configuration data
│       ├── secret.yaml           # Sensitive data (edit before deploy!)
│       ├── postgres.yaml         # PostgreSQL StatefulSet
│       ├── backend.yaml          # Backend Deployment + Service
│       ├── frontend.yaml         # Frontend Deployment + Service
│       └── ingress.yaml          # Ingress rules
│
├── helm/                         # Helm charts
│   └── todo-app/                 # Main chart
│       ├── Chart.yaml            # Chart metadata
│       ├── values.yaml           # Default values
│       ├── values-dev.yaml       # Development overrides
│       └── templates/            # Kubernetes templates
│           ├── namespace.yaml
│           ├── configmap.yaml
│           ├── secret.yaml
│           ├── backend/
│           │   ├── deployment.yaml
│           │   └── service.yaml
│           ├── frontend/
│           │   ├── deployment.yaml
│           │   └── service.yaml
│           ├── database/
│           │   ├── statefulset.yaml
│           │   └── service.yaml
│           └── ingress.yaml
│
├── scripts/                      # Utility scripts
│   └── k8s-deploy-kubectl.sh    # Deploy using kubectl
│
├── deploy.sh                     # Main deployment script
├── cleanup.sh                    # Cleanup script
├── KUBERNETES-SETUP.md           # Detailed setup guide
└── AIOPS-GUIDE.md               # AI tools integration guide
```

---

## Architecture

### Kubernetes Resources

| Resource | Name | Type | Replicas | Purpose |
|----------|------|------|----------|---------|
| Namespace | `todo-app` | Namespace | - | Resource isolation |
| Frontend | `frontend` | Deployment | 2 | Next.js application |
| Backend | `backend` | Deployment | 2 | FastAPI application |
| Database | `postgres` | StatefulSet | 1 | PostgreSQL database |
| Frontend Service | `frontend-service` | ClusterIP | - | Internal routing |
| Backend Service | `backend-service` | ClusterIP | - | Internal routing |
| DB Service | `postgres-service` | Headless | - | Database discovery |
| Ingress | `todo-ingress` | Ingress | - | External access |
| Config | `backend-config` | ConfigMap | - | Backend settings |
| Config | `frontend-config` | ConfigMap | - | Frontend settings |
| Secrets | `todo-secrets` | Secret | - | Credentials |

### Resource Allocation

**Per Pod:**
- CPU Request: 250m (0.25 cores)
- CPU Limit: 500m (0.5 cores)
- Memory Request: 256Mi
- Memory Limit: 512Mi

**Total Cluster Resources Needed:**
- CPU: ~2 cores (4 recommended)
- Memory: ~4GB (8GB recommended)
- Storage: ~5GB for PostgreSQL

---

## Deployment Methods

### Method 1: Helm (Recommended)

```bash
# Install
helm install todo-app ./helm/todo-app \
  --values ./helm/todo-app/values-dev.yaml \
  --namespace todo-app \
  --create-namespace

# Upgrade
helm upgrade todo-app ./helm/todo-app \
  --values ./helm/todo-app/values-dev.yaml \
  --namespace todo-app

# Uninstall
helm uninstall todo-app -n todo-app
```

**Advantages:**
- ✅ Templated configurations
- ✅ Easy rollback
- ✅ Environment-specific values
- ✅ Package versioning

### Method 2: kubectl

```bash
# Deploy
./scripts/k8s-deploy-kubectl.sh

# Or manually:
kubectl apply -f k8s/base/

# Delete
kubectl delete -f k8s/base/
```

**Advantages:**
- ✅ Simple and straightforward
- ✅ No additional tools
- ✅ Good for learning

---

## Configuration

### Before First Deployment

**1. Update Secrets** (`k8s/base/secret.yaml` or `helm/todo-app/values.yaml`):

```yaml
secrets:
  postgresPassword: "your-secure-password"  # Change this!
  jwtSecret: "your-jwt-secret"              # openssl rand -hex 32
  openaiApiKey: "sk-proj-your-real-key"    # Your OpenAI API key
```

**2. Optional: Customize Resources** (`helm/todo-app/values-dev.yaml`):

```yaml
backend:
  replicaCount: 2  # Number of backend pods
  resources:
    requests:
      memory: "256Mi"
      cpu: "250m"
```

---

## Accessing the Application

### Via Ingress (Default)

1. Application is available at: **http://todo.local**
2. Make sure `/etc/hosts` has been configured (done automatically by `deploy.sh`)

### Via Port Forward (Alternative)

```bash
# Frontend
kubectl port-forward -n todo-app svc/frontend-service 3000:3000
# Access: http://localhost:3000

# Backend
kubectl port-forward -n todo-app svc/backend-service 8000:8000
# Access: http://localhost:8000/docs
```

### Via Minikube Service

```bash
minikube service frontend-service -n todo-app
```

---

## Common Operations

### View Application Status

```bash
# All resources
kubectl get all -n todo-app

# Pods only
kubectl get pods -n todo-app

# Watch pods
kubectl get pods -n todo-app --watch

# Detailed pod info
kubectl describe pod <pod-name> -n todo-app
```

### View Logs

```bash
# Backend logs
kubectl logs -n todo-app -l app=backend --tail=50

# Frontend logs
kubectl logs -n todo-app -l app=frontend --tail=50

# PostgreSQL logs
kubectl logs -n todo-app statefulset/postgres --tail=50

# Follow logs
kubectl logs -n todo-app -l app=backend -f
```

### Scale Deployments

```bash
# Scale backend
kubectl scale deployment/backend -n todo-app --replicas=3

# Scale frontend
kubectl scale deployment/frontend -n todo-app --replicas=3

# Verify
kubectl get deployments -n todo-app
```

### Update Application

```bash
# Rebuild images (in Minikube's Docker)
eval $(minikube -p minikube docker-env)
docker build -t todo-backend:latest ./backend
docker build -t todo-frontend:latest ./frontend

# Restart deployments
kubectl rollout restart deployment/backend -n todo-app
kubectl rollout restart deployment/frontend -n todo-app

# Check rollout status
kubectl rollout status deployment/backend -n todo-app
```

### Execute Commands in Pods

```bash
# Backend shell
kubectl exec -it -n todo-app deployment/backend -- /bin/sh

# PostgreSQL shell
kubectl exec -it -n todo-app statefulset/postgres -- psql -U todouser -d todos

# Run single command
kubectl exec -n todo-app deployment/backend -- curl localhost:8000/health
```

---

## AIOps Tools

### kubectl-ai: Natural Language Commands

```bash
# Install
npm install -g kubectl-ai

# Usage
export OPENAI_API_KEY="your-key"
kubectl ai "show me all pods in todo-app namespace"
kubectl ai "scale backend deployment to 3 replicas"
kubectl ai "why is the backend pod crashing?"
```

See `AIOPS-GUIDE.md` for complete documentation.

### kagent: AI Troubleshooting

```bash
# Install
pip install kagent

# Usage
kagent auth add --backend openai
kagent analyze --namespace todo-app --explain
```

---

## Troubleshooting

### Pods Not Starting

```bash
# Check pod status
kubectl get pods -n todo-app

# Describe pod
kubectl describe pod <pod-name> -n todo-app

# Check logs
kubectl logs <pod-name> -n todo-app

# Common fixes:
# - Image not found: Rebuild in Minikube's Docker
# - CrashLoopBackOff: Check logs for errors
# - Pending: Check resource availability
```

### Database Connection Issues

```bash
# Check PostgreSQL is running
kubectl get statefulset/postgres -n todo-app

# Test connection from backend
kubectl exec -n todo-app deployment/backend -- \
  env | grep DATABASE_URL

# Check PostgreSQL logs
kubectl logs -n todo-app statefulset/postgres
```

### Ingress Not Working

```bash
# Check Ingress controller
kubectl get pods -n ingress-nginx

# Check Ingress resource
kubectl get ingress -n todo-app
kubectl describe ingress todo-ingress -n todo-app

# Verify /etc/hosts
cat /etc/hosts | grep todo.local

# Use port-forward as alternative
kubectl port-forward -n todo-app svc/frontend-service 3000:3000
```

### OpenAI Rate Limits

If you see "RateLimitError" in backend logs:
1. Check usage: https://platform.openai.com/usage
2. Add credits to your OpenAI account
3. Or generate a new API key
4. Update secret and restart backend

---

## Cleanup

### Automated Cleanup

```bash
./cleanup.sh
```

This will:
- Uninstall Helm release
- Delete namespace
- Remove /etc/hosts entry
- Optionally stop/delete Minikube

### Manual Cleanup

```bash
# Delete application
helm uninstall todo-app -n todo-app
kubectl delete namespace todo-app

# Clean /etc/hosts
sudo sed -i '/todo.local/d' /etc/hosts

# Stop Minikube
minikube stop

# Delete Minikube (complete cleanup)
minikube delete
```

---

## Next Steps

After successfully deploying Phase 4:

1. **Phase 5**: Cloud Deployment
   - Deploy to AWS EKS, GCP GKE, or Azure AKS
   - Configure cloud load balancer
   - Set up managed database

2. **Phase 6**: Observability
   - Prometheus metrics
   - Grafana dashboards
   - Log aggregation (ELK/Loki)

3. **Phase 7**: CI/CD
   - GitHub Actions pipeline
   - ArgoCD for GitOps
   - Automated testing

4. **Phase 8**: Advanced Features
   - Service mesh (Istio/Linkerd)
   - Horizontal Pod Autoscaling
   - Network policies
   - Certificate management

---

## Resources

- **Kubernetes**: https://kubernetes.io/docs/
- **Helm**: https://helm.sh/docs/
- **Minikube**: https://minikube.sigs.k8s.io/docs/
- **kubectl**: https://kubernetes.io/docs/reference/kubectl/

---

## Support

For issues or questions:

1. Check `KUBERNETES-SETUP.md` for detailed instructions
2. Review `AIOPS-GUIDE.md` for AI tools help
3. Check logs: `kubectl logs -n todo-app -l app=backend`
4. Use kubectl-ai: `kubectl ai "help me debug pod crashes"`

---

**Phase 4 Status**: ✅ Complete and tested
**Last Updated**: 2026-02-06
