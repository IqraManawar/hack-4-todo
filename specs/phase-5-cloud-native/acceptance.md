# Phase 5: Cloud-Native Architecture - Acceptance Criteria

## AC-1: DigitalOcean Infrastructure

### AC-1.1: Kubernetes Cluster
- [ ] DOKS cluster created and running
- [ ] Node pool auto-scaling configured
- [ ] kubectl access configured
- [ ] RBAC properly set up
- [ ] Cluster monitoring enabled

### AC-1.2: Managed Database
- [ ] PostgreSQL cluster created
- [ ] Private network connectivity
- [ ] Connection from pods works
- [ ] Backups enabled
- [ ] SSL connections enforced

### AC-1.3: Load Balancer
- [ ] DO Load Balancer provisioned
- [ ] TLS certificate installed
- [ ] Health checks passing
- [ ] Traffic routing correctly

### AC-1.4: Networking
- [ ] VPC created
- [ ] Private networking enabled
- [ ] DNS configured
- [ ] Firewall rules applied

## AC-2: Application Deployment

### AC-2.1: Production Deployment
- [ ] Helm chart deploys successfully
- [ ] All pods running and healthy
- [ ] Services accessible
- [ ] Ingress routing works
- [ ] TLS termination active

### AC-2.2: Auto-Scaling
- [ ] HPA configured for backend
- [ ] Scaling triggers on CPU
- [ ] Min/max replicas respected
- [ ] Scale up works under load
- [ ] Scale down works when idle

### AC-2.3: High Availability
- [ ] Multiple replicas running
- [ ] Pods spread across nodes
- [ ] No single point of failure
- [ ] Rolling updates work

## AC-3: Event-Driven Architecture

### AC-3.1: Message Broker
- [ ] NATS JetStream deployed
- [ ] Cluster mode enabled
- [ ] Persistence configured
- [ ] Health checks passing

### AC-3.2: Event Publishing
- [ ] todo.created events published
- [ ] todo.updated events published
- [ ] todo.completed events published
- [ ] todo.deleted events published
- [ ] Events include correlation IDs

### AC-3.3: Event Consuming
- [ ] Notification worker receives events
- [ ] Analytics worker processes events
- [ ] Consumer groups work
- [ ] Failed messages go to DLQ
- [ ] Retry logic works

### AC-3.4: Event Schema
- [ ] CloudEvents format used
- [ ] Schema validation in place
- [ ] Schema evolution supported

## AC-4: Observability

### AC-4.1: Metrics (Prometheus)
- [ ] Prometheus deployed
- [ ] Application metrics scraped
- [ ] Infrastructure metrics collected
- [ ] Custom metrics exposed
- [ ] Retention configured

### AC-4.2: Dashboards (Grafana)
- [ ] Grafana deployed
- [ ] Application dashboard created
- [ ] Infrastructure dashboard created
- [ ] Business metrics dashboard
- [ ] SSO/Auth configured

### AC-4.3: Logging (Loki)
- [ ] Loki deployed
- [ ] Logs aggregated from all pods
- [ ] Log queries work in Grafana
- [ ] Log retention policy set
- [ ] Structured logs parseable

### AC-4.4: Tracing (Jaeger/Tempo)
- [ ] Tracing backend deployed
- [ ] Traces propagated across services
- [ ] Trace visualization works
- [ ] Sampling configured
- [ ] Latency breakdown visible

### AC-4.5: Alerting
- [ ] Alert rules defined
- [ ] High error rate alert works
- [ ] High latency alert works
- [ ] Database health alert works
- [ ] Notification channel configured

## AC-5: Security

### AC-5.1: TLS/Certificates
- [ ] cert-manager deployed
- [ ] Let's Encrypt issuer configured
- [ ] Certificate auto-renewal works
- [ ] TLS 1.2+ only
- [ ] HTTPS redirect configured

### AC-5.2: Secrets Management
- [ ] Secrets stored securely
- [ ] No secrets in git
- [ ] Secret rotation possible
- [ ] Sealed Secrets (if GitOps)

### AC-5.3: Network Security
- [ ] Network policies applied
- [ ] Internal-only services protected
- [ ] Egress controlled
- [ ] Pod security standards enforced

## AC-6: GitOps (Optional)

### AC-6.1: ArgoCD
- [ ] ArgoCD deployed
- [ ] Applications synced from git
- [ ] Auto-sync enabled
- [ ] Rollback works
- [ ] UI accessible

## AC-7: Operations

### AC-7.1: Deployment
- [ ] Zero-downtime deployment
- [ ] Rollback procedure documented
- [ ] Canary deployment possible
- [ ] Blue-green possible

### AC-7.2: Disaster Recovery
- [ ] Database backup works
- [ ] Recovery tested
- [ ] RTO documented
- [ ] RPO documented

### AC-7.3: Cost Management
- [ ] Resource utilization monitored
- [ ] Cost alerts configured
- [ ] Right-sized resources

## Test Scenarios

### Scenario 1: Production Deployment
```bash
# Deploy to DigitalOcean
export KUBECONFIG=~/.kube/do-todo-config

# Install with production values
helm upgrade --install todo-app ./deploy/helm/todo-app \
  -f ./deploy/helm/todo-app/values-production.yaml \
  -f ./deploy/helm/todo-app/values-digitalocean.yaml

# Verify deployment
kubectl get pods -n todo-app
kubectl get ingress -n todo-app

# Test endpoint
curl https://todo.example.com/health
```

### Scenario 2: Event Flow Test
```bash
# Create a todo via API
curl -X POST https://todo.example.com/api/todos \
  -H "Authorization: Bearer $TOKEN" \
  -d '{"title": "Test event"}'

# Check NATS for event
nats stream info TODOS

# Verify consumer processed event
kubectl logs -l app=notification-worker -n todo-app
```

### Scenario 3: Auto-Scaling Test
```bash
# Generate load
hey -n 10000 -c 100 https://todo.example.com/api/health

# Watch HPA
kubectl get hpa -n todo-app -w

# Verify scale up
kubectl get pods -l app=backend -n todo-app
```

### Scenario 4: Observability Test
```bash
# Access Grafana
kubectl port-forward svc/grafana 3000:80 -n observability

# View dashboards
open http://localhost:3000

# Check metrics
curl http://todo-backend:8000/metrics

# Query Loki logs
logcli query '{app="todo-backend"}'

# View traces
kubectl port-forward svc/jaeger-query 16686:16686 -n observability
```

### Scenario 5: Failure Recovery
```bash
# Simulate pod failure
kubectl delete pod backend-xxx -n todo-app

# Verify automatic recovery
kubectl get pods -n todo-app -w

# Verify no data loss
curl https://todo.example.com/api/todos

# Check alerts fired
# (View in Grafana alerting)
```

## Performance Criteria

| Metric | Target | Measurement |
|--------|--------|-------------|
| API p99 latency | <500ms | Prometheus histogram |
| Event processing latency | <1s | Jaeger traces |
| Availability | 99.9% | Uptime monitoring |
| Error rate | <0.1% | Prometheus counter |
| Database query time | <100ms | Slow query logs |

## Cost Estimates (Monthly)

| Resource | Size | Estimated Cost |
|----------|------|----------------|
| DOKS Cluster (3 nodes) | s-2vcpu-4gb | ~$72 |
| Managed PostgreSQL | db-s-1vcpu-1gb | ~$15 |
| Load Balancer | Standard | ~$12 |
| Block Storage (50GB) | Standard | ~$5 |
| **Total** | | **~$104/month** |

## Definition of Done

Phase 5 is complete when:

1. All acceptance criteria above are met
2. Application running on DigitalOcean Kubernetes
3. TLS-secured public endpoint accessible
4. Event-driven architecture functional
5. Observability stack deployed and configured
6. Dashboards show meaningful data
7. Alerts configured and tested
8. Documentation for operations complete
9. Cost within budget
10. Ready for production traffic
