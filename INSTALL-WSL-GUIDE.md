# Installing Kubernetes Tools on WSL

This guide will help you install Docker, Minikube, kubectl, and Helm on Windows WSL.

## Prerequisites

- Windows 10/11 with WSL2 enabled
- Ubuntu or other Linux distro on WSL

## Option 1: Automated Installation (Recommended)

Run the automated installation script:

```bash
./install-k8s-tools.sh
```

This will guide you through installing all required tools.

## Option 2: Manual Installation

### 1. Install Docker Desktop for Windows

**Why Docker Desktop?** It provides the best integration with WSL2.

1. **Download Docker Desktop:**
   - Go to: https://www.docker.com/products/docker-desktop
   - Download Docker Desktop for Windows

2. **Install Docker Desktop:**
   - Run the installer
   - Enable WSL2 backend during installation
   - Restart your computer if prompted

3. **Enable WSL Integration:**
   - Open Docker Desktop
   - Go to Settings → Resources → WSL Integration
   - Enable integration with your Ubuntu distro
   - Click "Apply & Restart"

4. **Verify in WSL:**
   ```bash
   docker --version
   docker ps
   ```

### 2. Install kubectl

```bash
# Download kubectl
curl -LO "https://dl.k8s.io/release/$(curl -L -s https://dl.k8s.io/release/stable.txt)/bin/linux/amd64/kubectl"

# Make it executable
chmod +x kubectl

# Move to PATH
sudo mv kubectl /usr/local/bin/

# Verify
kubectl version --client
```

### 3. Install Minikube

```bash
# Download Minikube
curl -LO https://storage.googleapis.com/minikube/releases/latest/minikube-linux-amd64

# Make it executable
chmod +x minikube-linux-amd64

# Move to PATH
sudo mv minikube-linux-amd64 /usr/local/bin/minikube

# Verify
minikube version
```

### 4. Install Helm

```bash
# Install Helm using the official script
curl https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-3 | bash

# Verify
helm version
```

## Troubleshooting

### Docker permission denied

If you get permission denied when running docker commands:

```bash
# Add your user to docker group (if not using Docker Desktop)
sudo usermod -aG docker $USER

# Apply changes
newgrp docker

# Or logout and login again
```

### Docker not starting in WSL

If Docker commands don't work in WSL:

1. Make sure Docker Desktop is running on Windows
2. Check Settings → Resources → WSL Integration
3. Enable integration with your distro
4. Restart WSL:
   ```powershell
   # In PowerShell (Windows)
   wsl --shutdown
   ```
   Then reopen your WSL terminal

### Minikube won't start

If Minikube fails to start:

```bash
# Try with Docker driver explicitly
minikube start --driver=docker

# If still failing, try with more resources
minikube start --driver=docker --cpus=4 --memory=8192

# Check Minikube logs
minikube logs
```

### kubectl connection refused

If kubectl can't connect:

```bash
# Make sure Minikube is running
minikube status

# If not running, start it
minikube start

# Set kubectl context
kubectl config use-context minikube
```

## Verify Installation

Run this to verify everything is installed:

```bash
echo "=== Kubernetes Tools Verification ==="
echo ""
echo "Docker:"
docker --version && docker ps
echo ""
echo "kubectl:"
kubectl version --client
echo ""
echo "Minikube:"
minikube version
echo ""
echo "Helm:"
helm version
echo ""
echo "✓ All tools installed successfully!"
```

## Next Steps

Once all tools are installed:

1. **Start Minikube:**
   ```bash
   minikube start --driver=docker --cpus=4 --memory=8192
   ```

2. **Deploy the Todo App:**
   ```bash
   ./deploy.sh
   ```

3. **Access the application:**
   - http://todo.local

## Common WSL + Docker Desktop Issues

### Issue: Docker commands work but Minikube can't use Docker

**Solution:** Make sure Docker Desktop's Kubernetes is **disabled**:
1. Open Docker Desktop
2. Settings → Kubernetes
3. Uncheck "Enable Kubernetes"
4. Apply & Restart

### Issue: Minikube driver selection

For WSL with Docker Desktop, always use:
```bash
minikube start --driver=docker
```

Don't use: `--driver=hyperv` or `--driver=virtualbox` in WSL

### Issue: Resources

Minikube needs adequate resources:
- Minimum: 2 CPUs, 4GB RAM
- Recommended: 4 CPUs, 8GB RAM

Configure in Docker Desktop:
- Settings → Resources
- Increase Memory to at least 8GB
- Increase CPUs to at least 4

## Alternative: Kubernetes in Docker Desktop

If Minikube doesn't work, you can use Docker Desktop's built-in Kubernetes:

1. **Enable Kubernetes in Docker Desktop:**
   - Settings → Kubernetes
   - Check "Enable Kubernetes"
   - Apply & Restart

2. **Deploy without Minikube:**
   ```bash
   # Build images
   docker build -t todo-backend:latest ./backend
   docker build -t todo-frontend:latest ./frontend
   
   # Deploy with kubectl
   kubectl apply -f k8s/base/
   
   # Or with Helm
   helm install todo-app ./helm/todo-app --values ./helm/todo-app/values-dev.yaml
   ```

## Resources

- Docker Desktop: https://docs.docker.com/desktop/windows/wsl/
- WSL2: https://docs.microsoft.com/en-us/windows/wsl/
- Minikube: https://minikube.sigs.k8s.io/docs/
- kubectl: https://kubernetes.io/docs/tasks/tools/

## Support

If you encounter issues:
1. Check Docker Desktop is running
2. Verify WSL integration is enabled
3. Try `wsl --shutdown` and restart
4. Check logs: `minikube logs`
5. See KUBERNETES-SETUP.md for deployment help
