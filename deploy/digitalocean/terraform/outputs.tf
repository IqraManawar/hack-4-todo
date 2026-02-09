# Terraform outputs

# Kubernetes cluster outputs
output "kubernetes_cluster_id" {
  description = "ID of the DOKS cluster"
  value       = digitalocean_kubernetes_cluster.main.id
}

output "kubernetes_cluster_name" {
  description = "Name of the DOKS cluster"
  value       = digitalocean_kubernetes_cluster.main.name
}

output "kubernetes_cluster_endpoint" {
  description = "Kubernetes API endpoint"
  value       = digitalocean_kubernetes_cluster.main.endpoint
  sensitive   = true
}

output "kubernetes_version" {
  description = "Kubernetes version"
  value       = digitalocean_kubernetes_cluster.main.version
}

output "kubeconfig_path" {
  description = "Path to generated kubeconfig file"
  value       = local_file.kubeconfig.filename
}

# Database outputs
output "database_host" {
  description = "PostgreSQL host (private)"
  value       = digitalocean_database_cluster.postgres.private_host
  sensitive   = true
}

output "database_port" {
  description = "PostgreSQL port"
  value       = digitalocean_database_cluster.postgres.port
}

output "database_name" {
  description = "Database name"
  value       = digitalocean_database_db.todos.name
}

output "database_user" {
  description = "Database user"
  value       = digitalocean_database_user.app.name
}

output "database_password" {
  description = "Database password"
  value       = digitalocean_database_user.app.password
  sensitive   = true
}

output "database_uri" {
  description = "PostgreSQL connection URI (private network)"
  value       = "postgresql://${digitalocean_database_user.app.name}:${digitalocean_database_user.app.password}@${digitalocean_database_cluster.postgres.private_host}:${digitalocean_database_cluster.postgres.port}/${digitalocean_database_db.todos.name}?sslmode=require"
  sensitive   = true
}

output "database_connection_pool_uri" {
  description = "Connection pool URI"
  value       = digitalocean_database_connection_pool.default.private_uri
  sensitive   = true
}

# Networking outputs
output "vpc_id" {
  description = "VPC ID"
  value       = digitalocean_vpc.main.id
}

output "vpc_ip_range" {
  description = "VPC IP range"
  value       = digitalocean_vpc.main.ip_range
}

# Load balancer IP (available after ingress controller is deployed)
output "load_balancer_ip" {
  description = "Load balancer IP (check after deployment)"
  value       = "Run: kubectl get svc -n ingress-nginx ingress-nginx-controller -o jsonpath='{.status.loadBalancer.ingress[0].ip}'"
}

# Project output
output "project_id" {
  description = "DigitalOcean Project ID"
  value       = digitalocean_project.main.id
}

# Helm values for application deployment
output "helm_values" {
  description = "Values to use with Helm deployment"
  value = {
    database_host     = digitalocean_database_cluster.postgres.private_host
    database_port     = digitalocean_database_cluster.postgres.port
    database_name     = digitalocean_database_db.todos.name
    database_user     = digitalocean_database_user.app.name
    database_ssl      = true
    cluster_name      = digitalocean_kubernetes_cluster.main.name
  }
  sensitive = true
}
