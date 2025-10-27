terraform {
  required_providers { aws = { source = "hashicorp/aws", version = "~> 5.0" } }
}
provider "aws" { region = var.region }
# (Placeholder) - In real use, create EKS cluster, node groups, etc.
output "cluster_name" { value = "sentinelgraph-eks" }
