# Phase 4: Kubernetes Deployment - Acceptance Criteria

## AC-1: Containerization

### AC-1.1: Backend Container
- [ ] Dockerfile builds successfully
- [ ] Multi-stage build reduces image size
- [ ] Image runs as non-root user
- [ ] Health endpoint responds at /health
- [ ] All environment variables configurable
- [ ] No secrets baked into image

### AC-1.2: Frontend Container
- [ ] Dockerfile builds successfully
- [ ] Multi-stage build produces small image
- [ ] NGINX serves static files correctly
- [ ] Runtime environment variables work
- [ ] Gzip compression enabled
- [ ] Health check endpoint works

### AC-1.3: Images
- [ ] Images tagged with semantic versions
- [ ] Images pushed to registry successfully
- [ ] Image scan shows no critical vulnerabilities
- [ ] Images work on both arm64 and amd64 (optional)

## AC-2: Kubernetes Resources

### AC-2.1: Deployments
- [ ] Backend deployment creates pods
- [ ] Frontend deployment creates pods
- [ ] Pods reach Running state
- [ ] Replicas scale correctly
- [ ] Rolling updates work without downtime

### AC-2.2: Services
- [ ] Backend service accessible within cluster
- [ ] Frontend service accessible within cluster
- [ ] Database service resolves correctly
- [ ] Service discovery via DNS works

### AC-2.3: StatefulSet
- [ ] PostgreSQL StatefulSet creates pod
- [ ] Data persists across pod restarts
- [ ] Stable network identity maintained
- [ ] PVC bound and mounted correctly

### AC-2.4: Ingress
- [ ] Ingress resource created
- [ ] /api/* routes to backend
- [ ] /* routes to frontend
- [ ] TLS termination works (if configured)
- [ ] Host-based routing works

### AC-2.5: Configuration
- [ ] ConfigMaps created and mounted
- [ ] Secrets created and mounted
- [ ] Environment variables injected correctly
- [ ] Configuration changes trigger pod updates

## AC-3: Health and Reliability

### AC-3.1: Probes
- [ ] Liveness probes configured
- [ ] Readiness probes configured
- [ ] Probes correctly detect failures
- [ ] Unhealthy pods replaced automatically

### AC-3.2: Resource Management
- [ ] Resource requests set
- [ ] Resource limits set
- [ ] Pods scheduled based on resources
- [ ] No OOMKilled pods under normal load

### AC-3.3: High Availability
- [ ] Multiple replicas for stateless services
- [ ] Pod anti-affinity spreads pods
- [ ] PodDisruptionBudget prevents total outage
- [ ] Voluntary disruptions handled gracefully

## AC-4: Helm Charts

### AC-4.1: Chart Structure
- [ ] Chart.yaml valid
- [ ] values.yaml documented
- [ ] Templates render correctly
- [ ] Helpers defined in _helpers.tpl

### AC-4.2: Installation
- [ ] `helm install` succeeds
- [ ] `helm upgrade` succeeds
- [ ] `helm uninstall` cleans up resources
- [ ] `helm template` renders valid YAML

### AC-4.3: Configuration
- [ ] All values customizable
- [ ] Production values override defaults
- [ ] Conditional resources (enabled/disabled)
- [ ] Values validation works

## AC-5: Minikube Deployment

### AC-5.1: Setup
- [ ] Minikube starts successfully
- [ ] Ingress addon enabled
- [ ] Images built in Minikube Docker
- [ ] Helm chart installs successfully

### AC-5.2: Access
- [ ] Application accessible via Minikube IP
- [ ] Ingress routing works correctly
- [ ] All features functional
- [ ] Logs accessible via kubectl

### AC-5.3: Operations
- [ ] Can scale deployments
- [ ] Can view logs from pods
- [ ] Can exec into containers
- [ ] Can port-forward services

## AC-6: Networking

### AC-6.1: Internal Communication
- [ ] Backend can reach database
- [ ] Frontend can reach backend (if needed)
- [ ] Service DNS resolution works

### AC-6.2: External Communication
- [ ] Backend can reach Claude API
- [ ] Egress to internet works
- [ ] Network policies don't block required traffic

## AC-7: Storage

### AC-7.1: Persistent Volumes
- [ ] PVC created and bound
- [ ] Data survives pod restart
- [ ] Data survives StatefulSet recreation
- [ ] Volume expansion works (if supported)

## Test Scenarios

### Scenario 1: Fresh Deployment
```bash
# Start Minikube
minikube start

# Deploy application
helm install todo-app ./deploy/helm/todo-app

# Wait for pods
kubectl wait --for=condition=ready pod -l app=todo-app --timeout=120s

# Access application
curl http://$(minikube ip)/health
# Should return 200 OK
```

### Scenario 2: Rolling Update
```bash
# Update image tag
helm upgrade todo-app ./deploy/helm/todo-app \
  --set backend.image.tag=v1.1.0

# Verify zero downtime
# (continuous requests should not fail)
while true; do curl -s http://$(minikube ip)/health; sleep 1; done
```

### Scenario 3: Database Persistence
```bash
# Create some data via API
curl -X POST http://$(minikube ip)/api/todos ...

# Delete and recreate database pod
kubectl delete pod postgres-0

# Wait for pod to restart
kubectl wait --for=condition=ready pod postgres-0

# Verify data still exists
curl http://$(minikube ip)/api/todos
# Should return previously created data
```

### Scenario 4: Scaling
```bash
# Scale backend replicas
kubectl scale deployment backend --replicas=5

# Verify all pods running
kubectl get pods -l app=backend
# Should show 5 pods

# HPA scales based on load (if enabled)
kubectl get hpa
```

### Scenario 5: Failure Recovery
```bash
# Kill a backend pod
kubectl delete pod backend-xxx

# New pod should be created automatically
kubectl get pods -l app=backend -w
# Should show new pod starting

# Service should continue working
curl http://$(minikube ip)/api/health
# Should succeed (other replica handles request)
```

## Performance Criteria

| Metric | Target |
|--------|--------|
| Pod startup time | <30 seconds |
| Deployment rollout | <2 minutes |
| Image size (backend) | <200MB |
| Image size (frontend) | <50MB |
| Resource efficiency | >50% utilization |

## Definition of Done

Phase 4 is complete when:

1. All acceptance criteria above are met
2. Dockerfiles optimized and secure
3. Kubernetes manifests validated
4. Helm chart fully functional
5. Minikube deployment documented
6. All services run and communicate correctly
7. Data persists across restarts
8. Ready for cloud deployment (Phase 5)
9. Documentation covers common operations
