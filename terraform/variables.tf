variable "aws_region" { type = string; default = "ap-south-1" }
variable "cluster_name" { type = string; default = "devops-platform" }
variable "kubernetes_version" { type = string; default = "1.30" }
variable "vpc_id" { type = string }
variable "private_subnet_ids" { type = list(string) }
