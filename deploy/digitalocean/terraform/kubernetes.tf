# DigitalOcean Kubernetes (DOKS) cluster configuration

resource "digitalocean_kubernetes_cluster" "main" {
  name         = "${var.project_name}-cluster-${var.environment}"
  region       = var.region
  version      = var.kubernetes_version
  vpc_uuid     = digitalocean_vpc.main.id
  auto_upgrade = true
  surge_upgrade = true

  tags = var.tags

  # Default node pool with auto-scaling
  node_pool {
    name       = "default-pool"
    size       = var.node_pool_size
    auto_scale = true
    min_nodes  = var.node_pool_min
    max_nodes  = var.node_pool_max

    labels = {
      environment = var.environment
      purpose     = "general"
    }

    tags = var.tags
  }

  maintenance_policy {
    start_time = "04:00"
    day        = "sunday"
  }
}

# Install NGINX Ingress Controller
resource "helm_release" "nginx_ingress" {
  name             = "ingress-nginx"
  repository       = "https://kubernetes.github.io/ingress-nginx"
  chart            = "ingress-nginx"
  namespace        = "ingress-nginx"
  create_namespace = true
  version          = "4.9.0"

  set {
    name  = "controller.service.type"
    value = "LoadBalancer"
  }

  set {
    name  = "controller.service.annotations.service\\.beta\\.kubernetes\\.io/do-loadbalancer-name"
    value = "${var.project_name}-lb-${var.environment}"
  }

  set {
    name  = "controller.service.annotations.service\\.beta\\.kubernetes\\.io/do-loadbalancer-protocol"
    value = "http"
  }

  set {
    name  = "controller.service.annotations.service\\.beta\\.kubernetes\\.io/do-loadbalancer-tls-ports"
    value = "443"
  }

  set {
    name  = "controller.service.annotations.service\\.beta\\.kubernetes\\.io/do-loadbalancer-certificate-id"
    value = ""  # Will be set after cert-manager issues certificate
  }

  set {
    name  = "controller.metrics.enabled"
    value = "true"
  }

  set {
    name  = "controller.metrics.serviceMonitor.enabled"
    value = "true"
  }

  depends_on = [digitalocean_kubernetes_cluster.main]
}

# Install cert-manager for TLS
resource "helm_release" "cert_manager" {
  name             = "cert-manager"
  repository       = "https://charts.jetstack.io"
  chart            = "cert-manager"
  namespace        = "cert-manager"
  create_namespace = true
  version          = "1.14.0"

  set {
    name  = "installCRDs"
    value = "true"
  }

  set {
    name  = "prometheus.enabled"
    value = "true"
  }

  depends_on = [digitalocean_kubernetes_cluster.main]
}

# Create ClusterIssuer for Let's Encrypt
resource "kubernetes_manifest" "letsencrypt_issuer" {
  manifest = {
    apiVersion = "cert-manager.io/v1"
    kind       = "ClusterIssuer"
    metadata = {
      name = "letsencrypt-prod"
    }
    spec = {
      acme = {
        email  = "admin@${var.domain}"
        server = "https://acme-v02.api.letsencrypt.org/directory"
        privateKeySecretRef = {
          name = "letsencrypt-prod-key"
        }
        solvers = [{
          http01 = {
            ingress = {
              class = "nginx"
            }
          }
        }]
      }
    }
  }

  depends_on = [helm_release.cert_manager]
}

# Create staging issuer for testing
resource "kubernetes_manifest" "letsencrypt_staging_issuer" {
  manifest = {
    apiVersion = "cert-manager.io/v1"
    kind       = "ClusterIssuer"
    metadata = {
      name = "letsencrypt-staging"
    }
    spec = {
      acme = {
        email  = "admin@${var.domain}"
        server = "https://acme-staging-v02.api.letsencrypt.org/directory"
        privateKeySecretRef = {
          name = "letsencrypt-staging-key"
        }
        solvers = [{
          http01 = {
            ingress = {
              class = "nginx"
            }
          }
        }]
      }
    }
  }

  depends_on = [helm_release.cert_manager]
}

# Save kubeconfig locally
resource "local_file" "kubeconfig" {
  content  = digitalocean_kubernetes_cluster.main.kube_config[0].raw_config
  filename = "${path.module}/kubeconfig-${var.environment}.yaml"

  file_permission = "0600"
}
