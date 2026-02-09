# Terraform variables for DigitalOcean infrastructure

variable "do_token" {
  description = "DigitalOcean API token"
  type        = string
  sensitive   = true
}

variable "region" {
  description = "DigitalOcean region"
  type        = string
  default     = "nyc1"
}

variable "environment" {
  description = "Environment name (dev, staging, production)"
  type        = string
  default     = "production"
}

variable "project_name" {
  description = "Project name for resource naming"
  type        = string
  default     = "todo-app"
}

# Kubernetes cluster configuration
variable "kubernetes_version" {
  description = "Kubernetes version for DOKS"
  type        = string
  default     = "1.29.1-do.0"
}

variable "node_pool_size" {
  description = "Size of nodes in the default pool"
  type        = string
  default     = "s-2vcpu-4gb"
}

variable "node_pool_min" {
  description = "Minimum nodes in the pool"
  type        = number
  default     = 2
}

variable "node_pool_max" {
  description = "Maximum nodes in the pool"
  type        = number
  default     = 5
}

# Database configuration
variable "database_size" {
  description = "Size of the managed PostgreSQL instance"
  type        = string
  default     = "db-s-1vcpu-1gb"
}

variable "database_version" {
  description = "PostgreSQL version"
  type        = string
  default     = "16"
}

variable "database_node_count" {
  description = "Number of database nodes (1 for basic, 2+ for HA)"
  type        = number
  default     = 1
}

# Application configuration
variable "domain" {
  description = "Domain name for the application"
  type        = string
  default     = "todo.example.com"
}

variable "jwt_secret" {
  description = "JWT secret for authentication"
  type        = string
  sensitive   = true
}

variable "openai_api_key" {
  description = "OpenAI API key for AI features"
  type        = string
  sensitive   = true
  default     = ""
}

# Tags
variable "tags" {
  description = "Tags to apply to resources"
  type        = list(string)
  default     = ["todo-app", "managed-by-terraform"]
}
