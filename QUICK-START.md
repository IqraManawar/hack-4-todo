# Todo App - Quick Start Guide

## 🚀 Get Started in 3 Steps

### Step 1: Prerequisites

```bash
# Install required tools
# - Docker: https://docs.docker.com/get-docker/
# - Minikube: https://minikube.sigs.k8s.io/docs/start/
# - kubectl: https://kubernetes.io/docs/tasks/tools/
# - Helm: https://helm.sh/docs/intro/install/

# Verify installations
docker --version
minikube version
kubectl version --client
helm version
```

### Step 2: Deploy to Kubernetes

```bash
# Clone repository
git clone <your-repo>
cd hackathon-todo

# Run automated deployment
./deploy.sh
```

### Step 3: Access Application

```bash
# Open in browser
open http://todo.local

# Or use port-forward if Ingress isn't working
kubectl port-forward -n todo-app svc/frontend-service 3000:3000
# Then: http://localhost:3000
```

---

## 📋 Development Modes

### Local Development (No Kubernetes)

```bash
# Backend
cd backend
source venv/bin/activate
uvicorn app.main:app --reload

# Frontend  
cd frontend
npm run dev
```

Access:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Docker Compose

```bash
docker-compose up

# Access: http://localhost:3000
```

### Kubernetes (Production-like)

```bash
./deploy.sh

# Access: http://todo.local
```

---

## 🛠️ Common Commands

```bash
# View application
kubectl get pods -n todo-app

# View logs
kubectl logs -n todo-app -l app=backend --tail=50

# Scale application
kubectl scale deployment/backend -n todo-app --replicas=3

# Update application
./deploy.sh  # Rebuilds and redeploys

# Cleanup
./cleanup.sh
```

---

## 📖 Full Documentation

- **Kubernetes Setup**: See `KUBERNETES-SETUP.md`
- **AIOps Tools**: See `AIOPS-GUIDE.md`
- **Phase 4 Details**: See `PHASE-4-README.md`
- **Project Overview**: See `README.md`

---

## ⚡ Troubleshooting

**Pods not starting?**
```bash
kubectl describe pod <pod-name> -n todo-app
kubectl logs <pod-name> -n todo-app
```

**Can't access http://todo.local?**
```bash
# Check /etc/hosts
cat /etc/hosts | grep todo.local

# Add if missing
echo "$(minikube ip) todo.local" | sudo tee -a /etc/hosts

# Or use port-forward
kubectl port-forward -n todo-app svc/frontend-service 3000:3000
```

**OpenAI errors?**
- Update `k8s/base/secret.yaml` with your API key
- Or set in `helm/todo-app/values.yaml`
- Redeploy: `helm upgrade todo-app ./helm/todo-app`

---

## 🎯 What's Included

✅ Frontend: Next.js with AI chat interface  
✅ Backend: FastAPI with OpenAI integration  
✅ Database: PostgreSQL with persistence  
✅ AI Chatbot: Natural language task management  
✅ Kubernetes: Production-ready deployment  
✅ Helm Charts: Easy configuration management  
✅ AIOps: kubectl-ai and kagent integration  
✅ Documentation: Complete guides and examples  

---

**Ready to deploy? Run `./deploy.sh` and you're good to go!** 🚀
