terraform {
  required_version = ">= 1.7.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.70"
    }
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = "~> 2.33"
    }
  }

  # Remote state backend (uncomment and supply bucket/table in production)
  # backend "s3" {
  #   bucket         = "orderflow-terraform-state"
  #   key            = "prod/eks/terraform.tfstate"
  #   region         = "us-east-1"
  #   dynamodb_table = "orderflow-terraform-locks"
  #   encrypt        = true
  # }
}

provider "aws" {
  region = var.aws_region

  default_tags {
    tags = {
      Project     = var.project_name
      Environment = var.environment
      ManagedBy   = "Terraform"
    }
  }
}
