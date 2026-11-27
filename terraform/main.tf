# Infrastructure blueprint for a small AWS EKS environment.
# Pin providers/modules and review costs before applying.
terraform {
  required_version = ">= 1.6.0"
  required_providers { aws = { source = "hashicorp/aws", version = "~> 5.0" } }
}
provider "aws" { region = var.aws_region }
module "eks" {
  source  = "terraform-aws-modules/eks/aws"
  version = "~> 20.0"
  cluster_name    = var.cluster_name
  cluster_version = var.kubernetes_version
  vpc_id        = var.vpc_id
  subnet_ids    = var.private_subnet_ids
  cluster_endpoint_public_access = false
  cluster_endpoint_private_access = true
  enable_irsa = true
  eks_managed_node_groups = {
    general = { instance_types = ["t3.medium"], min_size = 2, max_size = 4, desired_size = 2 }
  }
}
