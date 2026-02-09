# Kubernetes Deployment Guide

This guide walks you through deploying the Todo application to a local Minikube cluster.

## Prerequisites

### Required Software

1. **Docker** (for building images)
   ```bash
   # Check if Docker is installed
   docker --version
   # Should show: Docker version 20.x or higher
   ```

2. **Minikube** (local Kubernetes cluster)
   ```bash
   # Install on Linux/WSL
   curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
   sudo install minikube-linux-amd64 /usr/local/bin/minikube
   
   # Verify installation
   minikube version
   ```

3. **kubectl** (Kubernetes CLI)
   ```bash
   # Install kubectl
   curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
   sudo install -o root -g root -m 0755 kubectl /usr/local/bin/kubectl
   
   # Verify installation
   kubectl version --client
   ```

4. **Helm** (Kubernetes package manager)
   ```bash
   # Install Helm
   curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
   
   # Verify installation
   helm version
   ```

## Step 1: Start Minikube

```bash
# Start Minikube with Docker driver
minikube start --driver=docker --cpus=4 --memory=8192

# Verify cluster is running
minikube status

# Enable Ingress addon (required for routing)
minikube addons enable ingress

# Check addons
minikube addons list
```

## Step 2: Build Docker Images

**IMPORTANT**: Build images inside Minikube's Docker environment:

```bash
# Configure shell to use Minikube's Docker daemon
eval $(minikube -p minikube docker-env)

# Build backend image
cd backend
docker build -t todo-backend:latest .

# Build frontend image  
cd ../frontend
docker build -t todo-frontend:latest .

# Verify images are in Minikube
docker images | grep todo
```

## Step 3: Configure Secrets

Edit `k8s/base/secret.yaml` or `helm/todo-app/values.yaml` and update:

```yaml
# Update these values:
POSTGRES_PASSWORD: your-secure-password
JWT_SECRET: your-jwt-secret  # Generate with: openssl rand -hex 32
OPENAI_API_KEY: sk-proj-your-actual-openai-key
```

## Step 4: Deploy Using Kubectl (Option 1)

```bash
# Apply all manifests
kubectl apply -f k8s/base/

# Check deployment status
kubectl get all -n todo-app

# Watch pods come up
kubectl get pods -n todo-app --watch

# Check logs if needed
kubectl logs -n todo-app deployment/backend
kubectl logs -n todo-app deployment/frontend
```

## Step 5: Deploy Using Helm (Option 2 - Recommended)

```bash
# Install the chart
helm install todo-app ./helm/todo-app \
  --values ./helm/todo-app/values-dev.yaml \
  --namespace todo-app \
  --create-namespace

# Check release status
helm status todo-app -n todo-app

# List releases
helm list -n todo-app

# Check deployed resources
kubectl get all -n todo-app
```

## Step 6: Access the Application

### Add domain to /etc/hosts

```bash
# Get Minikube IP
minikube ip
# Example output: 192.168.49.2

# Add to /etc/hosts (Linux/WSL) or C:\Windows\System32\drivers\etc\hosts (Windows)
sudo bash -c 'echo "$(minikube ip) todo.local" >> /etc/hosts'
```

### Access the application

```bash
# Option 1: Open in browser
minikube service frontend-service -n todo-app

# Option 2: Use the Ingress URL
echo "Application available at: http://todo.local"

# Option 3: Port forward (if Ingress isn't working)
kubectl port-forward -n todo-app svc/frontend-service 3000:3000
kubectl port-forward -n todo-app svc/backend-service 8000:8000
```

Open browser: **http://todo.local**

## Step 7: Verify Deployment

```bash
# Check all pods are running
kubectl get pods -n todo-app
# Should show:
# NAME                        READY   STATUS    RESTARTS   AGE
# backend-xxx                 1/1     Running   0          2m
# frontend-xxx                1/1     Running   0          2m
# postgres-0                  1/1     Running   0          2m

# Check services
kubectl get svc -n todo-app

# Check ingress
kubectl get ingress -n todo-app

# Test backend health
kubectl exec -n todo-app deployment/backend -- curl localhost:8000/health
# Should return: {"status":"healthy"}

# Check logs
kubectl logs -n todo-app -l app=backend --tail=50
kubectl logs -n todo-app -l app=frontend --tail=50
kubectl logs -n todo-app statefulset/postgres --tail=50
```

## Scaling

```bash
# Scale backend to 3 replicas
kubectl scale deployment/backend -n todo-app --replicas=3

# Scale frontend to 3 replicas
kubectl scale deployment/frontend -n todo-app --replicas=3

# Verify scaling
kubectl get deployments -n todo-app
```

## Updating the Application

### Using kubectl

```bash
# Rebuild images (remember to use Minikube's Docker)
eval $(minikube -p minikube docker-env)
docker build -t todo-backend:latest ./backend
docker build -t todo-frontend:latest ./frontend

# Restart deployments to pull new images
kubectl rollout restart deployment/backend -n todo-app
kubectl rollout restart deployment/frontend -n todo-app

# Check rollout status
kubectl rollout status deployment/backend -n todo-app
kubectl rollout status deployment/frontend -n todo-app
```

### Using Helm

```bash
# Update values if needed
# Edit helm/todo-app/values-dev.yaml

# Upgrade release
helm upgrade todo-app ./helm/todo-app \
  --values ./helm/todo-app/values-dev.yaml \
  --namespace todo-app

# Check upgrade status
helm history todo-app -n todo-app
```

## Troubleshooting

### Pods not starting

```bash
# Describe pod to see events
kubectl describe pod <pod-name> -n todo-app

# Check pod logs
kubectl logs <pod-name> -n todo-app

# Common issues:
# - Image pull errors: Make sure images were built in Minikube's Docker
# - CrashLoopBackOff: Check logs for application errors
# - Pending: Check if enough resources available
```

### Database connection issues

```bash
# Check if PostgreSQL is running
kubectl get statefulset/postgres -n todo-app

# Check PostgreSQL logs
kubectl logs statefulset/postgres -n todo-app

# Test database connection from backend pod
kubectl exec -n todo-app deployment/backend -- \
  env | grep DATABASE_URL
```

### Ingress not working

```bash
# Check Ingress controller is running
kubectl get pods -n ingress-nginx

# Check Ingress resource
kubectl describe ingress todo-ingress -n todo-app

# Check if domain resolves
ping todo.local

# Alternative: Use port-forward
kubectl port-forward -n todo-app svc/frontend-service 3000:3000
```

## Cleanup

```bash
# Using Helm
helm uninstall todo-app -n todo-app
kubectl delete namespace todo-app

# Using kubectl
kubectl delete -f k8s/base/

# Stop Minikube
minikube stop

# Delete Minikube cluster
minikube delete
```

## Useful Commands

```bash
# Get cluster info
kubectl cluster-info

# Get all resources in namespace
kubectl get all -n todo-app

# Get events (helpful for debugging)
kubectl get events -n todo-app --sort-by='.lastTimestamp'

# Execute command in pod
kubectl exec -it -n todo-app deployment/backend -- /bin/sh

# Copy files from pod
kubectl cp -n todo-app backend-xxx:/app/todos.db ./todos.db

# View resource usage
kubectl top nodes
kubectl top pods -n todo-app

# Access Minikube dashboard
minikube dashboard
```

## Next Steps

- Set up monitoring with Prometheus/Grafana
- Configure Horizontal Pod Autoscaling (HPA)
- Add network policies for security
- Set up GitOps with ArgoCD
- Deploy to cloud Kubernetes (EKS, GKE, AKS)
