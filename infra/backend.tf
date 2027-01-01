# infra/backend.tf  (create the state bucket once by hand or in a bootstrap stack)
terraform {
  backend "s3" {
    bucket       = "michael-admin-tfstate"
    key          = "data-course/terraform.tfstate"
    region       = "eu-central-1"
    use_lockfile = true          # S3-native locking (Terraform 1.10+)
  }
}
