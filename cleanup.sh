#!/bin/bash

# Cleanup script for Todo App Kubernetes deployment

GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m'

NAMESPACE="todo-app"
HELM_RELEASE="todo-app"

echo "======================================"
echo "  Todo App Cleanup"
echo "======================================"
echo ""

read -p "This will delete all Todo App resources. Continue? (y/N): " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Cleanup cancelled"
    exit 0
fi

echo ""
echo "Cleaning up resources..."

# Uninstall Helm release
if helm list -n $NAMESPACE | grep -q $HELM_RELEASE; then
    echo -e "${YELLOW}Uninstalling Helm release...${NC}"
    helm uninstall $HELM_RELEASE -n $NAMESPACE
    echo -e "${GREEN}✓ Helm release uninstalled${NC}"
fi

# Delete namespace
if kubectl get namespace $NAMESPACE &> /dev/null; then
    echo -e "${YELLOW}Deleting namespace...${NC}"
    kubectl delete namespace $NAMESPACE --wait=true
    echo -e "${GREEN}✓ Namespace deleted${NC}"
fi

# Remove from /etc/hosts
if grep -q "todo.local" /etc/hosts; then
    echo -e "${YELLOW}Removing todo.local from /etc/hosts (requires sudo)...${NC}"
    sudo sed -i '/todo.local/d' /etc/hosts
    echo -e "${GREEN}✓ /etc/hosts cleaned${NC}"
fi

echo ""
read -p "Stop Minikube cluster? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}Stopping Minikube...${NC}"
    minikube stop
    echo -e "${GREEN}✓ Minikube stopped${NC}"
fi

echo ""
read -p "Delete Minikube cluster entirely? (y/N): " -n 1 -r
echo
if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo -e "${YELLOW}Deleting Minikube cluster...${NC}"
    minikube delete
    echo -e "${GREEN}✓ Minikube cluster deleted${NC}"
fi

echo ""
echo -e "${GREEN}Cleanup complete!${NC}"
