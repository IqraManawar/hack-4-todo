#!/bin/bash

# Todo App Kubernetes Deployment Script
# This script automates the deployment of the Todo application to Minikube

set -e  # Exit on error

# Add ~/.local/bin to PATH for user-installed tools
export PATH="$HOME/.local/bin:$PATH"

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Configuration
NAMESPACE="todo-app"
HELM_RELEASE="todo-app"
HELM_CHART_PATH="./helm/todo-app"
VALUES_FILE="./helm/todo-app/values-dev.yaml"

echo "======================================"
echo "  Todo App Kubernetes Deployment"
echo "======================================"
echo ""

# Function to print colored messages
log_info() {
    echo -e "${GREEN}✓ $1${NC}"
}

log_warn() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

log_error() {
    echo -e "${RED}✗ $1${NC}"
}

# Step 1: Check prerequisites
echo "Step 1: Checking prerequisites..."

if ! command -v minikube &> /dev/null; then
    log_error "Minikube not found. Please install Minikube first."
    exit 1
fi
log_info "Minikube installed"

if ! command -v kubectl &> /dev/null; then
    log_error "kubectl not found. Please install kubectl first."
    exit 1
fi
log_info "kubectl installed"

if ! command -v helm &> /dev/null; then
    log_error "Helm not found. Please install Helm first."
    exit 1
fi
log_info "Helm installed"

if ! command -v docker &> /dev/null; then
    log_error "Docker not found. Please install Docker first."
    exit 1
fi
log_info "Docker installed"

# Step 2: Start Minikube
echo ""
echo "Step 2: Starting Minikube..."

if minikube status &> /dev/null; then
    log_info "Minikube already running"
else
    log_info "Starting Minikube cluster..."
    minikube start --driver=docker --cpus=4 --memory=8192
    log_info "Minikube started"
fi

# Enable Ingress addon
echo ""
echo "Step 3: Enabling Ingress..."
minikube addons enable ingress
log_info "Ingress enabled"

# Step 4: Build Docker images
echo ""
echo "Step 4: Building Docker images..."

log_info "Configuring Docker to use Minikube's daemon..."
eval $(minikube -p minikube docker-env)

log_info "Building backend image..."
docker build -t todo-backend:latest ./backend
log_info "Backend image built"

log_info "Building frontend image..."
docker build -t todo-frontend:latest ./frontend
log_info "Frontend image built"

# Verify images
log_info "Docker images available in Minikube:"
docker images | grep todo

# Step 5: Deploy using Helm
echo ""
echo "Step 5: Deploying with Helm..."

# Check if release already exists
if helm list -n $NAMESPACE | grep -q $HELM_RELEASE; then
    log_warn "Release '$HELM_RELEASE' already exists. Upgrading..."
    helm upgrade $HELM_RELEASE $HELM_CHART_PATH \
        --values $VALUES_FILE \
        --namespace $NAMESPACE \
        --wait \
        --timeout 5m
    log_info "Helm release upgraded"
else
    log_info "Installing new Helm release..."
    helm install $HELM_RELEASE $HELM_CHART_PATH \
        --values $VALUES_FILE \
        --namespace $NAMESPACE \
        --create-namespace \
        --wait \
        --timeout 5m
    log_info "Helm release installed"
fi

# Step 6: Wait for pods to be ready
echo ""
echo "Step 6: Waiting for pods to be ready..."

kubectl wait --for=condition=ready pod \
    -l app=postgres \
    -n $NAMESPACE \
    --timeout=300s
log_info "PostgreSQL ready"

kubectl wait --for=condition=ready pod \
    -l app=backend \
    -n $NAMESPACE \
    --timeout=300s
log_info "Backend ready"

kubectl wait --for=condition=ready pod \
    -l app=frontend \
    -n $NAMESPACE \
    --timeout=300s
log_info "Frontend ready"

# Step 7: Configure /etc/hosts
echo ""
echo "Step 7: Configuring /etc/hosts..."

MINIKUBE_IP=$(minikube ip)
HOSTS_ENTRY="$MINIKUBE_IP todo.local"

if grep -q "todo.local" /etc/hosts; then
    log_info "/etc/hosts already configured"
else
    log_warn "Adding 'todo.local' to /etc/hosts (requires sudo)"
    echo "$HOSTS_ENTRY" | sudo tee -a /etc/hosts > /dev/null
    log_info "/etc/hosts configured"
fi

# Step 8: Display deployment status
echo ""
echo "======================================"
echo "  Deployment Summary"
echo "======================================"
echo ""

kubectl get all -n $NAMESPACE

echo ""
echo "======================================"
echo "  Access Information"
echo "======================================"
echo ""
echo -e "${GREEN}Application URL:${NC} http://todo.local"
echo -e "${GREEN}Minikube IP:${NC} $MINIKUBE_IP"
echo ""
echo "If Ingress isn't working, use port-forward:"
echo "  kubectl port-forward -n $NAMESPACE svc/frontend-service 3000:3000"
echo "  kubectl port-forward -n $NAMESPACE svc/backend-service 8000:8000"
echo ""

# Step 9: Health checks
echo "======================================"
echo "  Health Checks"
echo "======================================"
echo ""

# Check backend health
if kubectl exec -n $NAMESPACE deployment/backend -- curl -s localhost:8000/health | grep -q "healthy"; then
    log_info "Backend health check passed"
else
    log_warn "Backend health check failed"
fi

# Check PostgreSQL
if kubectl exec -n $NAMESPACE statefulset/postgres -- pg_isready -U todouser &> /dev/null; then
    log_info "PostgreSQL health check passed"
else
    log_warn "PostgreSQL health check failed"
fi

echo ""
echo "======================================"
echo "  Useful Commands"
echo "======================================"
echo ""
echo "View logs:"
echo "  kubectl logs -n $NAMESPACE -l app=backend --tail=50"
echo "  kubectl logs -n $NAMESPACE -l app=frontend --tail=50"
echo ""
echo "Scale deployments:"
echo "  kubectl scale deployment/backend -n $NAMESPACE --replicas=3"
echo ""
echo "Update application:"
echo "  ./deploy.sh  # Re-run this script"
echo ""
echo "Cleanup:"
echo "  ./cleanup.sh"
echo ""
echo -e "${GREEN}Deployment complete!${NC}"
echo ""
