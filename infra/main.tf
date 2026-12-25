# A sketch: the cluster Tiffin runs on, and a database for each environment, in Mumbai.
terraform {
  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 8.0"
    }
  }
}

variable "project" {
  type = string
}

variable "db_password" {
  type      = string
  sensitive = true
}

variable "staging_db_password" {
  type      = string
  sensitive = true
}

provider "google" {
  project = var.project
  region  = "asia-south1"
}

resource "google_container_cluster" "tiffin" {
  name             = "tiffin"
  location         = "asia-south1"
  enable_autopilot = true
}

resource "google_sql_database_instance" "tiffin" {
  name             = "tiffin"
  database_version = "POSTGRES_18"

  settings {
    edition           = "ENTERPRISE"
    tier              = "db-custom-1-3840"
    availability_type = "REGIONAL"

    backup_configuration {
      enabled                        = true
      point_in_time_recovery_enabled = true
    }
  }
}

resource "google_sql_database" "orders" {
  name     = "tiffin"
  instance = google_sql_database_instance.tiffin.name
}

resource "google_sql_user" "app" {
  name     = "tiffin"
  instance = google_sql_database_instance.tiffin.name
  password = var.db_password
}

output "database_address" {
  value = google_sql_database_instance.tiffin.public_ip_address
}

# Staging has its own database server: smaller promises, and no customers' orders.
resource "google_sql_database_instance" "staging" {
  name             = "tiffin-staging"
  database_version = "POSTGRES_18"

  settings {
    edition           = "ENTERPRISE"
    tier              = "db-custom-1-3840"
    availability_type = "ZONAL"
  }
}

resource "google_sql_database" "staging_orders" {
  name     = "tiffin"
  instance = google_sql_database_instance.staging.name
}

resource "google_sql_user" "staging_app" {
  name     = "tiffin"
  instance = google_sql_database_instance.staging.name
  password = var.staging_db_password
}

output "staging_database_address" {
  value = google_sql_database_instance.staging.public_ip_address
}
