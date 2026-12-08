variable "region" {
  description = "The AWS region to deploy resources in."
  type        = string
  default     = "eu-west-2"
}

variable "project_name" {
  description = "The name of the project."
  type        = string
  default     = "nahid-url-shortener"
}

variable "vpc_cidr" {
  description = "The CIDR block for the VPC."
  type        = string
  default     = "10.0.0.0/16"
}

variable "aws_region" {
  description = "The AWS region to deploy resources in."
  type        = string
  default     = "eu-west-2"
}

variable "acm_certificate_arn" {
  description = "ARN of the Issued ACM SSL certificate for url-shortener.nahidahmed.co.uk"
  type        = string
  default     = "arn:aws:acm:eu-west-2:582995371931:certificate/22633a19-8bab-4c8e-85d2-30e178048f08"
}
