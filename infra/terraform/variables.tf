variable "project_name" {
  description = "Project identifier used across AWS resources"
  type        = string
  default     = "orderflow-devops"
}

variable "environment" {
  description = "Deployment environment (staging, prod)"
  type        = string
  default     = "prod"
}

variable "aws_region" {
  description = "AWS region for EKS and ECR infrastructure"
  type        = string
  default     = "us-east-1"
}

variable "vpc_cidr" {
  description = "CIDR block for the dedicated VPC"
  type        = string
  default     = "10.20.0.0/16"
}

variable "cluster_version" {
  description = "Kubernetes control plane version"
  type        = string
  default     = "1.31"
}

variable "node_instance_types" {
  description = "EC2 instance types for the EKS managed node group"
  type        = list(string)
  default     = ["t3.medium"]
}

variable "desired_nodes" {
  description = "Desired number of worker nodes"
  type        = number
  default     = 2
}
