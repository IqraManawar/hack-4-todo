# Phase 4: Local Kubernetes Deployment

## Overview

**Goal**: Deploy the Todo application to a local Kubernetes cluster using Minikube with Helm charts and AIOps tools.

**Timeline**: Days 22-28 (Week 4)

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Minikube Cluster                        │
│                                                              │
│  ┌────────────────┐         ┌──────────────────┐           │
│  │   Ingress      │────────▶│   Frontend       │           │
│  │   Controller   │         │   (Next.js)      │           │
│  └────────────────┘         │   Deployment     │           │
│         │                   └──────────────────┘           │
│         │                            │                      │
│         │                            ▼                      │
│         │                   ┌──────────────────┐           │
│         └──────────────────▶│   Backend        │           │
│                             │   (FastAPI)      │           │
│                             │   Deployment     │           │
│                             └──────────────────┘           │
│                                      │                      │
│                                      ▼                      │
│                             ┌──────────────────┐           │
│                             │   PostgreSQL     │           │
│                             │   StatefulSet    │           │
│                             └──────────────────┘           │
└─────────────────────────────────────────────────────────────┘
```

## Components

- **Frontend**: Next.js (2 replicas)
- **Backend**: FastAPI (2 replicas)
- **Database**: PostgreSQL StatefulSet (1 replica)
- **Ingress**: NGINX Ingress Controller
- **Helm**: Package manager
- **AIOps**: kubectl-ai, kagent

## Success Criteria

- [ ] All pods running and healthy
- [ ] Services accessible via Ingress
- [ ] Database data persists
- [ ] Helm chart deploys successfully
- [ ] AIOps tools working
