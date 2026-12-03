terraform {
  required_version = ">= 1.5.0"
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~>6.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~>3.6"
    }
  }

  backend "s3" {
    bucket  = "nahid-url-shortener-tfstate"
    key     = "nahid-url-shortener/tfstate"
    region  = "eu-west-2"
    encrypt = true
  }
}

provider "aws" {
  region = var.region

  default_tags {
    tags = {
      Project    = "nahid-url-shortener"
      managed_by = "Terraform"
    }
  }
}