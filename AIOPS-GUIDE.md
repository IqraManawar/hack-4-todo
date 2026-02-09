# AIOps Tools Integration Guide

This guide covers setting up AI-powered Kubernetes operations tools: `kubectl-ai` and `kagent`.

## Table of Contents

- [kubectl-ai: Natural Language Kubernetes Commands](#kubectl-ai)
- [kagent: AI-Powered Troubleshooting](#kagent)
- [Example Workflows](#example-workflows)

---

## kubectl-ai

`kubectl-ai` allows you to interact with your Kubernetes cluster using natural language.

### Installation

```bash
# Option 1: Using npm
npm install -g kubectl-ai

# Option 2: Using pip
pip install kubectl-ai

# Option 3: From source
git clone https://github.com/sozercan/kubectl-ai
cd kubectl-ai
make install
```

### Configuration

```bash
# Configure OpenAI API key
export OPENAI_API_KEY="sk-your-openai-api-key"

# Or add to ~/.bashrc or ~/.zshrc
echo 'export OPENAI_API_KEY="sk-your-key"' >> ~/.bashrc
source ~/.bashrc

# Verify installation
kubectl ai version
```

### Basic Usage

```bash
# Natural language queries
kubectl ai "show me all pods in todo-app namespace"
kubectl ai "list services in default namespace"
kubectl ai "get deployment details for backend in todo-app"

# Resource management
kubectl ai "scale backend deployment to 5 replicas in todo-app"
kubectl ai "restart all pods in todo-app namespace"
kubectl ai "delete pod frontend-xxx in todo-app"

# Debugging
kubectl ai "why is my backend pod crashing in todo-app?"
kubectl ai "show logs from backend pod"
kubectl ai "describe the latest failing pod in todo-app"

# Complex operations
kubectl ai "create a configmap named test-config with key=value in todo-app"
kubectl ai "expose deployment backend on port 8000 in todo-app namespace"
```

### Advanced Features

#### Interactive Mode

```bash
# Start interactive session
kubectl ai interactive

# Now you can chat naturally:
> Show me all failing pods
> What's using the most CPU?
> Scale down the frontend
> Exit
```

#### Safety Mode

```bash
# Dry-run mode (shows what would happen)
kubectl ai --dry-run "delete all pods in todo-app"

# Confirmation mode (asks before executing)
kubectl ai --confirm "scale deployment backend to 10"
```

#### Custom Context

```bash
# Set default namespace
kubectl ai --namespace todo-app "show all pods"

# Use specific kubeconfig
kubectl ai --kubeconfig ~/.kube/minikube "get nodes"
```

### Example Scenarios for Todo App

```bash
# Deployment
kubectl ai "deploy the todo-app helm chart with dev values"

# Monitoring
kubectl ai "show me resource usage of all pods in todo-app"
kubectl ai "which pod is using the most memory in todo-app?"
kubectl ai "are all pods healthy in todo-app namespace?"

# Troubleshooting
kubectl ai "why can't the backend connect to postgres?"
kubectl ai "show me error logs from the last 10 minutes"
kubectl ai "what events happened in todo-app namespace?"

# Scaling
kubectl ai "scale backend to handle more traffic"
kubectl ai "autoscale frontend based on CPU usage"

# Cleanup
kubectl ai "delete all completed jobs in todo-app"
kubectl ai "restart pods that have been running for more than 7 days"
```

---

## kagent

`kagent` is an AI-powered Kubernetes troubleshooting agent that provides intelligent diagnostics and recommendations.

### Installation

```bash
# Using pip
pip install kagent

# Using cargo (if you have Rust installed)
cargo install kagent

# Or download binary from releases
wget https://github.com/k8sgpt-ai/k8sgpt/releases/latest/download/kagent-linux-amd64
chmod +x kagent-linux-amd64
sudo mv kagent-linux-amd64 /usr/local/bin/kagent

# Verify installation
kagent version
```

### Configuration

```bash
# Configure AI backend (OpenAI)
kagent auth add --backend openai --model gpt-4
# Enter your OpenAI API key when prompted

# Or use environment variable
export KAGENT_OPENAI_API_KEY="sk-your-key"

# Configure for other backends
kagent auth add --backend azureopenai  # Azure OpenAI
kagent auth add --backend localai      # Local AI models
```

### Basic Usage

#### Analyze Cluster

```bash
# Analyze entire cluster
kagent analyze

# Analyze specific namespace
kagent analyze --namespace todo-app

# Explain findings
kagent analyze --explain

# Filter by resource type
kagent analyze --filter=Pod
kagent analyze --filter=Deployment
```

#### Generate Reports

```bash
# Generate text report
kagent analyze --output=text

# Generate JSON report
kagent analyze --output=json

# Generate HTML report
kagent analyze --output=html > cluster-report.html
```

#### Interactive Mode

```bash
# Start interactive troubleshooting session
kagent serve

# Access web UI
open http://localhost:8080
```

### Example Scenarios for Todo App

#### Deployment Issues

```bash
# Diagnose why pods aren't starting
kagent analyze --namespace todo-app --filter=Pod --explain

# Example output:
# Problem: backend-xxx is in CrashLoopBackOff
# Root Cause: Database connection failed
# Recommendation: Check DATABASE_URL secret and verify postgres service is running
# Fix: kubectl get secret todo-secrets -n todo-app -o yaml
```

#### Performance Issues

```bash
# Analyze resource usage
kagent analyze --namespace todo-app --filter=HorizontalPodAutoscaler

# Get AI recommendations
# Example output:
# Issue: Backend pods hitting memory limit
# Impact: Frequent restarts, degraded performance
# Recommendation: Increase memory limit from 512Mi to 1Gi
# Fix: Update values.yaml and helm upgrade
```

#### Configuration Issues

```bash
# Check for misconfigured services
kagent analyze --filter=Service,Ingress --explain

# Example output:
# Problem: Ingress has no backends
# Cause: frontend-service selector doesn't match any pods
# Fix: Verify pod labels match service selector
```

### Advanced Features

#### Custom Filters

```bash
# Combine multiple filters
kagent analyze --filter=Pod,Deployment,StatefulSet

# Filter by labels
kagent analyze --label-selector="app=backend"
```

#### Integration with CI/CD

```bash
# Use in scripts (exit code 0 = no issues, 1 = issues found)
if ! kagent analyze --namespace todo-app --explain; then
    echo "Issues detected, check logs"
    exit 1
fi
```

#### Continuous Monitoring

```bash
# Run periodic analysis
watch -n 300 "kagent analyze --namespace todo-app"

# Or set up as a CronJob in Kubernetes
```

---

## Example Workflows

### Workflow 1: Debugging Crashed Pod

```bash
# 1. Identify the problem
kubectl ai "show me all pods that are not running in todo-app"

# 2. Get AI diagnosis
kagent analyze --namespace todo-app --filter=Pod --explain

# 3. Check specific pod
kubectl ai "show me logs from the crashed backend pod"

# 4. Get detailed events
kubectl ai "describe events for backend deployment"

# 5. Fix based on AI recommendation
kubectl ai "restart backend deployment in todo-app"
```

### Workflow 2: Performance Optimization

```bash
# 1. Check current resource usage
kubectl ai "what's the CPU and memory usage of all pods in todo-app?"

# 2. Get optimization recommendations
kagent analyze --namespace todo-app --explain

# 3. Implement recommendations
kubectl ai "scale backend deployment to 3 replicas"
kubectl ai "increase memory limit for postgres to 1Gi"

# 4. Verify improvements
kubectl ai "show me resource usage after the changes"
```

### Workflow 3: Pre-deployment Validation

```bash
# 1. Analyze current state
kagent analyze --namespace todo-app --output=json > pre-deploy.json

# 2. Apply changes
helm upgrade todo-app ./helm/todo-app --namespace todo-app

# 3. Analyze post-deployment
kagent analyze --namespace todo-app --output=json > post-deploy.json

# 4. Compare reports
diff pre-deploy.json post-deploy.json

# 5. Get AI insights on changes
kubectl ai "explain the differences in deployment"
```

### Workflow 4: Security Audit

```bash
# 1. Check for security issues
kagent analyze --filter=Secret,ConfigMap,ServiceAccount

# 2. Review exposed secrets
kubectl ai "are any secrets exposed in todo-app?"

# 3. Check network policies
kubectl ai "show me all network policies in todo-app"

# 4. Implement AI recommendations
# Follow kagent's suggestions for securing resources
```

---

## Best Practices

### kubectl-ai

1. **Use Descriptive Queries**: Be specific about what you want
   - ❌ "show pods"
   - ✅ "show all running pods in todo-app namespace"

2. **Verify Before Executing**: Use `--dry-run` for destructive operations
   ```bash
   kubectl ai --dry-run "delete all pods in todo-app"
   ```

3. **Set Context**: Avoid repeating namespace by setting default
   ```bash
   kubectl config set-context --current --namespace=todo-app
   ```

### kagent

1. **Regular Analysis**: Run kagent regularly to catch issues early
   ```bash
   # Daily health check
   kagent analyze --explain >> daily-checks.log
   ```

2. **Act on Recommendations**: Don't ignore AI suggestions
   - Review all recommendations
   - Prioritize by severity
   - Track implemented fixes

3. **Keep AI Models Updated**: Use latest models for better insights
   ```bash
   kagent auth update --backend openai --model gpt-4
   ```

---

## Troubleshooting AIOps Tools

### kubectl-ai Not Working

```bash
# Check API key
echo $OPENAI_API_KEY

# Verify kubectl context
kubectl config current-context

# Test basic kubectl
kubectl get nodes

# Check kubectl-ai logs
kubectl ai --debug "show nodes"
```

### kagent Analysis Failing

```bash
# Verify authentication
kagent auth list

# Check cluster connectivity
kubectl cluster-info

# Run with verbose mode
kagent analyze --verbose

# Clear cache
kagent cache clean
```

---

## Cost Optimization

Both tools use OpenAI API which incurs costs:

- **kubectl-ai**: ~$0.001-0.01 per query (depending on complexity)
- **kagent**: ~$0.01-0.05 per analysis

**Tips to reduce costs:**

1. Use local AI models when possible
2. Cache results for frequently run queries
3. Set usage limits in OpenAI account
4. Use simpler models for basic queries (gpt-3.5-turbo vs gpt-4)

---

## Alternative AI Tools

- **k9s + AI**: Terminal UI with AI assistant
- **Lens + AI**: Desktop Kubernetes IDE with AI
- **Kubewatch + GPT**: Automated monitoring with AI alerts
- **ChatOps**: Slack/Teams integration for natural language K8s

---

## Further Reading

- [kubectl-ai GitHub](https://github.com/sozercan/kubectl-ai)
- [K8sGPT Documentation](https://k8sgpt.ai/)
- [Kubernetes AI Best Practices](https://kubernetes.io/docs/concepts/ai/)
