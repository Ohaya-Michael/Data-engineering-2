#infra/main.tf
#module "bronze" { source = "./modules/lake_bucket", name = "${var.prefix}-bronze" }
#module "gold"   { source = "./modules/lake_bucket", name = "${var.prefix}-gold" }
# infra/main.tf
module "bronze" {
  source = "./modules/lake_bucket"
  name   = "${var.prefix}-bronze"
}
module "gold" {
  source = "./modules/lake_bucket"
  name   = "${var.prefix}-gold"
}
