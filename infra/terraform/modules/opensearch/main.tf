terraform {
  required_providers { aws = { source = "hashicorp/aws", version = "~> 5.0" } }
}
provider "aws" { region = var.region }
# Placeholder for OpenSearch domain
output "opensearch_endpoint" { value = "https://opensearch.example" }
