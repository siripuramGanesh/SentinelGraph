terraform { required_version = ">= 1.5.0" }
provider "aws" { region = var.region }

module "vpc" {
  source = "../../modules/vpc"
  region = var.region
  cidr   = "10.42.0.0/16"
}

module "eks" {
  source = "../../modules/eks"
  region = var.region
}

module "opensearch" {
  source = "../../modules/opensearch"
  region = var.region
}

output "vpc_id" { value = module.vpc.vpc_id }
output "cluster_name" { value = module.eks.cluster_name }
output "opensearch_endpoint" { value = module.opensearch.opensearch_endpoint }
