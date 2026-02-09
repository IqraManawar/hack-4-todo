# DigitalOcean Managed PostgreSQL configuration

resource "digitalocean_database_cluster" "postgres" {
  name                 = "${var.project_name}-db-${var.environment}"
  engine               = "pg"
  version              = var.database_version
  size                 = var.database_size
  region               = var.region
  node_count           = var.database_node_count
  private_network_uuid = digitalocean_vpc.main.id

  tags = var.tags

  maintenance_window {
    day  = "sunday"
    hour = "03:00:00"
  }
}

# Create application database
resource "digitalocean_database_db" "todos" {
  cluster_id = digitalocean_database_cluster.postgres.id
  name       = "todos"
}

# Create application user
resource "digitalocean_database_user" "app" {
  cluster_id = digitalocean_database_cluster.postgres.id
  name       = "todoapp"
}

# Configure firewall to only allow access from Kubernetes cluster
resource "digitalocean_database_firewall" "postgres" {
  cluster_id = digitalocean_database_cluster.postgres.id

  rule {
    type  = "k8s"
    value = digitalocean_kubernetes_cluster.main.id
  }
}

# Connection pool for better connection management
resource "digitalocean_database_connection_pool" "default" {
  cluster_id = digitalocean_database_cluster.postgres.id
  name       = "todo-pool"
  mode       = "transaction"
  size       = 10
  db_name    = digitalocean_database_db.todos.name
  user       = digitalocean_database_user.app.name
}
