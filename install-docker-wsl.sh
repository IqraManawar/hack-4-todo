#!/bin/bash

# Docker Installation Script for WSL
# This script installs Docker Engine directly in WSL

set -e

echo "======================================"
echo "  Docker Engine Installation (WSL)"
echo "======================================"
echo ""

# Check if running in WSL
if ! grep -qi microsoft /proc/version; then
    echo "Warning: This doesn't appear to be WSL"
    read -p "Continue anyway? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 1
    fi
fi

# Check if Docker is already installed
if command -v docker &> /dev/null; then
    echo "Docker is already installed: $(docker --version)"
    read -p "Reinstall? (y/N): " -n 1 -r
    echo
    if [[ ! $REPLY =~ ^[Yy]$ ]]; then
        exit 0
    fi
fi

echo "Step 1: Downloading Docker installation script..."
curl -fsSL https://get.docker.com -o /tmp/get-docker.sh

echo ""
echo "Step 2: Installing Docker (requires sudo)..."
echo "You will be prompted for your password."
sudo sh /tmp/get-docker.sh

echo ""
echo "Step 3: Adding current user to docker group..."
sudo usermod -aG docker $USER

echo ""
echo "Step 4: Starting Docker service..."
sudo service docker start

echo ""
echo "======================================"
echo "  Docker Installation Complete!"
echo "======================================"
echo ""
echo "Important: To use Docker without sudo, you need to:"
echo "  1. Log out and log back in, OR"
echo "  2. Run: newgrp docker"
echo ""
echo "To start Docker service automatically, run:"
echo "  sudo service docker start"
echo ""
echo "Verify installation:"
echo "  docker --version"
echo "  docker ps"
echo ""
