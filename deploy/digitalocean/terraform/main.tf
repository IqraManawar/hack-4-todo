# Main Terraform configuration for DigitalOcean infrastructure

provider "digitalocean" {
  token = var.do_token
}

# Configure Kubernetes provider to use DOKS cluster
provider "kubernetes" {
  host  = digitalocean_kubernetes_cluster.main.endpoint
  token = digitalocean_kubernetes_cluster.main.kube_config[0].token
  cluster_ca_certificate = base64decode(
    digitalocean_kubernetes_cluster.main.kube_config[0].cluster_ca_certificate
  )
}

# Configure Helm provider
provider "helm" {
  kubernetes {
    host  = digitalocean_kubernetes_cluster.main.endpoint
    token = digitalocean_kubernetes_cluster.main.kube_config[0].token
    cluster_ca_certificate = base64decode(
      digitalocean_kubernetes_cluster.main.kube_config[0].cluster_ca_certificate
    )
  }
}

# Data source for available Kubernetes versions
data "digitalocean_kubernetes_versions" "available" {
  version_prefix = "1.29."
}

# DigitalOcean Project for organization
resource "digitalocean_project" "main" {
  name        = "${var.project_name}-${var.environment}"
  description = "Todo application ${var.environment} environment"
  purpose     = "Web Application"
  environment = var.environment == "production" ? "Production" : "Development"

  resources = [
    digitalocean_kubernetes_cluster.main.urn,
    digitalocean_database_cluster.postgres.urn,
  ]
}
