locals {
  cluster_name = "${var.project_name}-${var.environment}-eks"
}

resource "aws_kms_key" "eks_secrets" {
  description             = "KMS key for EKS etcd secrets and ECR encryption"
  deletion_window_in_days = 7
  enable_key_rotation     = true
}

resource "aws_ecr_repository" "orderflow" {
  name                 = "${var.project_name}/orderflow-api"
  image_tag_mutability = "IMMUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }

  encryption_configuration {
    encryption_type = "KMS"
    kms_key         = aws_kms_key.eks_secrets.arn
  }
}

module "vpc" {
  source = "./modules/vpc"

  project_name = var.project_name
  environment  = var.environment
  vpc_cidr     = var.vpc_cidr
}

module "eks" {
  source = "./modules/eks"

  cluster_name        = local.cluster_name
  cluster_version     = var.cluster_version
  vpc_id              = module.vpc.vpc_id
  private_subnet_ids  = module.vpc.private_subnet_ids
  kms_key_arn         = aws_kms_key.eks_secrets.arn
  node_instance_types = var.node_instance_types
  desired_nodes       = var.desired_nodes
}
