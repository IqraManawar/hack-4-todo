#!/bin/bash

# Kubernetes Tools Installation Script for WSL/Linux
# This script installs: Docker, Minikube, kubectl, and Helm

set -e

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

log_info() {
    echo -e "${GREEN}✓ $1${NC}"
}

log_warn() {
    echo -e "${YELLOW}⚠ $1${NC}"
}

log_error() {
    echo -e "${RED}✗ $1${NC}"
}

echo "======================================"
echo "  Kubernetes Tools Installation"
echo "======================================"
echo ""

# Check if running in WSL
if grep -qi microsoft /proc/version; then
    log_info "Detected WSL environment"
    IS_WSL=true
else
    log_info "Detected Linux environment"
    IS_WSL=false
fi

# Step 1: Install Docker
echo ""
echo "Step 1: Installing Docker..."

if command -v docker &> /dev/null; then
    log_info "Docker already installed ($(docker --version))"
else
    if [ "$IS_WSL" = true ]; then
        log_warn "For WSL, Docker Desktop for Windows is recommended"
        log_warn "Download from: https://www.docker.com/products/docker-desktop"
        log_warn ""
        log_warn "After installing Docker Desktop:"
        log_warn "  1. Open Docker Desktop"
        log_warn "  2. Go to Settings > Resources > WSL Integration"
        log_warn "  3. Enable integration with your WSL distro"
        log_warn ""
        read -p "Have you installed Docker Desktop and enabled WSL integration? (y/N): " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            log_error "Please install Docker Desktop first, then run this script again"
            exit 1
        fi
    else
        log_info "Installing Docker..."
        curl -fsSL https://get.docker.com -o /tmp/get-docker.sh
        sudo sh /tmp/get-docker.sh
        sudo usermod -aG docker $USER
        log_info "Docker installed"
        log_warn "You may need to log out and back in for group changes to take effect"
    fi
fi

# Step 2: Install kubectl
echo ""
echo "Step 2: Installing kubectl..."

if command -v kubectl &> /dev/null; then
    log_info "kubectl already installed ($(kubectl version --client --short 2>/dev/null || kubectl version --client))"
else
    log_info "Downloading kubectl..."
    curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"
    chmod +x kubectl
    sudo mv kubectl /usr/local/bin/
    log_info "kubectl installed"
fi

# Step 3: Install Minikube
echo ""
echo "Step 3: Installing Minikube..."

if command -v minikube &> /dev/null; then
    log_info "Minikube already installed ($(minikube version --short))"
else
    log_info "Downloading Minikube..."
    curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64
    chmod +x minikube-linux-amd64
    sudo mv minikube-linux-amd64 /usr/local/bin/minikube
    log_info "Minikube installed"
fi

# Step 4: Install Helm
echo ""
echo "Step 4: Installing Helm..."

if command -v helm &> /dev/null; then
    log_info "Helm already installed ($(helm version --short))"
else
    log_info "Installing Helm..."
    curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash
    log_info "Helm installed"
fi

# Verification
echo ""
echo "======================================"
echo "  Verification"
echo "======================================"
echo ""

DOCKER_OK=false
KUBECTL_OK=false
MINIKUBE_OK=false
HELM_OK=false

if command -v docker &> /dev/null && docker ps &> /dev/null; then
    log_info "Docker: $(docker --version)"
    DOCKER_OK=true
elif command -v docker &> /dev/null; then
    log_warn "Docker installed but not running or permission denied"
    log_warn "  Fix: Start Docker Desktop or run: sudo usermod -aG docker $USER"
    DOCKER_OK=false
else
    log_error "Docker: Not installed"
fi

if command -v kubectl &> /dev/null; then
    log_info "kubectl: $(kubectl version --client --short 2>/dev/null || echo "$(kubectl version --client 2>&1 | grep 'Client Version' | cut -d: -f2)")"
    KUBECTL_OK=true
else
    log_error "kubectl: Not installed"
fi

if command -v minikube &> /dev/null; then
    log_info "Minikube: $(minikube version --short)"
    MINIKUBE_OK=true
else
    log_error "Minikube: Not installed"
fi

if command -v helm &> /dev/null; then
    log_info "Helm: $(helm version --short)"
    HELM_OK=true
else
    log_error "Helm: Not installed"
fi

echo ""
echo "======================================"
echo "  Installation Summary"
echo "======================================"
echo ""

if [ "$DOCKER_OK" = true ] && [ "$KUBECTL_OK" = true ] && [ "$MINIKUBE_OK" = true ] && [ "$HELM_OK" = true ]; then
    log_info "All tools installed successfully!"
    echo ""
    echo "Next steps:"
    echo "  1. If Docker permission errors: newgrp docker (or restart terminal)"
    echo "  2. Run deployment: ./deploy.sh"
    echo ""
else
    log_warn "Some tools are missing or not working"
    echo ""
    echo "Common issues:"
    echo "  - Docker not running: Start Docker Desktop"
    echo "  - Permission denied: Run 'newgrp docker' or restart terminal"
    echo "  - WSL: Ensure Docker Desktop WSL integration is enabled"
    echo ""
fi

echo "Detailed installation guide: KUBERNETES-SETUP.md"
echo ""
