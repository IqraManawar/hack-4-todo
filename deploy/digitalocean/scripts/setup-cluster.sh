#!/bin/bash
# Setup DigitalOcean Kubernetes cluster and deploy Todo App
# Usage: ./setup-cluster.sh [environment]

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
DEPLOY_DIR="$(dirname "$SCRIPT_DIR")"
ROOT_DIR="$(dirname "$(dirname "$DEPLOY_DIR")")"
ENVIRONMENT="${1:-production}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

log_info() { echo -e "${GREEN}[INFO]${NC} $1"; }
log_warn() { echo -e "${YELLOW}[WARN]${NC} $1"; }
log_error() { echo -e "${RED}[ERROR]${NC} $1"; }

# Check required tools
check_requirements() {
    log_info "Checking requirements..."

    local required_tools=("terraform" "kubectl" "helm" "doctl")
    for tool in "${required_tools[@]}"; do
        if ! command -v "$tool" &> /dev/null; then
            log_error "$tool is required but not installed"
            exit 1
        fi
    done

    # Check DigitalOcean authentication
    if ! doctl account get &> /dev/null; then
        log_error "Not authenticated with DigitalOcean. Run: doctl auth init"
        exit 1
    fi

    log_info "All requirements met"
}

# Initialize and apply Terraform
deploy_infrastructure() {
    log_info "Deploying infrastructure with Terraform..."

    cd "$DEPLOY_DIR/terraform"

    # Initialize Terraform
    terraform init

    # Plan and apply
    terraform plan -out=tfplan -var-file="terraform.tfvars"
    terraform apply tfplan

    # Get outputs
    export KUBECONFIG="$DEPLOY_DIR/terraform/kubeconfig-$ENVIRONMENT.yaml"
    log_info "Infrastructure deployed. Kubeconfig saved to: $KUBECONFIG"
}

# Install observability stack
install_observability() {
    log_info "Installing observability stack..."

    # Create observability namespace
    kubectl create namespace observability --dry-run=client -o yaml | kubectl apply -f -

    # Add Helm repositories
    helm repo add prometheus-community https://prometheus-community.github.io/helm-charts
    helm repo add grafana https://grafana.github.io/helm-charts
    helm repo update

    # Install Prometheus stack
    log_info "Installing Prometheus..."
    helm upgrade --install prometheus prometheus-community/kube-prometheus-stack \
        -n observability \
        -f "$ROOT_DIR/deploy/observability/prometheus/values.yaml" \
        --wait

    # Install Loki
    log_info "Installing Loki..."
    helm upgrade --install loki grafana/loki-stack \
        -n observability \
        -f "$ROOT_DIR/deploy/observability/loki/values.yaml" \
        --wait

    # Install Jaeger
    log_info "Installing Jaeger..."
    helm repo add jaegertracing https://jaegertracing.github.io/helm-charts
    helm repo update
    helm upgrade --install jaeger jaegertracing/jaeger \
        -n observability \
        -f "$ROOT_DIR/deploy/observability/jaeger/values.yaml" \
        --wait

    # Install Grafana
    log_info "Installing Grafana..."
    helm upgrade --install grafana grafana/grafana \
        -n observability \
        -f "$ROOT_DIR/deploy/observability/grafana/values.yaml" \
        --wait

    log_info "Observability stack installed"
}

# Install NATS messaging
install_messaging() {
    log_info "Installing NATS JetStream..."

    helm repo add nats https://nats-io.github.io/k8s/helm/charts/
    helm repo update

    helm upgrade --install nats nats/nats \
        -n todo-app \
        --create-namespace \
        -f "$ROOT_DIR/deploy/messaging/nats/values.yaml" \
        --wait

    # Apply stream configuration
    kubectl apply -f "$ROOT_DIR/deploy/messaging/nats/streams.yaml"

    log_info "NATS JetStream installed"
}

# Deploy the application
deploy_application() {
    log_info "Deploying Todo App..."

    # Create secrets (should be done securely in production)
    log_warn "Creating secrets - ensure proper secret management in production!"

    # Get database connection info from Terraform
    cd "$DEPLOY_DIR/terraform"
    DB_HOST=$(terraform output -raw database_host 2>/dev/null || echo "")
    DB_USER=$(terraform output -raw database_user 2>/dev/null || echo "")
    DB_PASSWORD=$(terraform output -raw database_password 2>/dev/null || echo "")

    # Create Kubernetes secret
    kubectl create secret generic todo-app-secrets \
        -n todo-app \
        --from-literal=DATABASE_URL="postgresql://${DB_USER}:${DB_PASSWORD}@${DB_HOST}:25060/todos?sslmode=require" \
        --from-literal=JWT_SECRET="${JWT_SECRET:-$(openssl rand -hex 32)}" \
        --from-literal=OPENAI_API_KEY="${OPENAI_API_KEY:-}" \
        --dry-run=client -o yaml | kubectl apply -f -

    # Deploy with Helm
    helm upgrade --install todo-app "$ROOT_DIR/helm/todo-app" \
        -n todo-app \
        -f "$ROOT_DIR/helm/todo-app/values-production.yaml" \
        --set secrets.postgresUser="$DB_USER" \
        --set secrets.postgresPassword="$DB_PASSWORD" \
        --wait

    log_info "Todo App deployed"
}

# Get deployment status
get_status() {
    log_info "Deployment Status:"
    echo ""

    echo "=== Pods ==="
    kubectl get pods -n todo-app
    echo ""

    echo "=== Services ==="
    kubectl get svc -n todo-app
    echo ""

    echo "=== Ingress ==="
    kubectl get ingress -n todo-app
    echo ""

    # Get Load Balancer IP
    LB_IP=$(kubectl get svc -n ingress-nginx ingress-nginx-controller \
        -o jsonpath='{.status.loadBalancer.ingress[0].ip}' 2>/dev/null || echo "pending")

    echo "=== Access URLs ==="
    echo "Load Balancer IP: $LB_IP"
    echo "Application: https://todo.example.com (after DNS setup)"
    echo "Grafana: https://grafana.todo.example.com"
    echo "Jaeger: https://jaeger.todo.example.com"
}

# Main execution
main() {
    log_info "Starting Phase 5 deployment for environment: $ENVIRONMENT"

    check_requirements
    deploy_infrastructure
    install_observability
    install_messaging
    deploy_application
    get_status

    log_info "Phase 5 deployment complete!"
    log_info "Next steps:"
    echo "  1. Configure DNS to point to the Load Balancer IP"
    echo "  2. Wait for TLS certificates to be issued"
    echo "  3. Access the application at https://todo.example.com"
}

main "$@"
