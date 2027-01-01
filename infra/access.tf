# infra/access.tf
resource "aws_glue_catalog_database" "lake" { name = replace("${var.prefix}_lake", "-", "_") }

data "aws_iam_policy_document" "pipeline" {
  statement {
    actions   = ["s3:GetObject", "s3:PutObject", "s3:DeleteObject"]
    resources = ["${module.bronze.arn}/*", "${module.gold.arn}/*"]
  }
  statement {
    actions   = ["s3:ListBucket"]
    resources = [module.bronze.arn, module.gold.arn]
  }
}
resource "aws_iam_policy" "pipeline" {
  name   = "${var.prefix}-pipeline"
  policy = data.aws_iam_policy_document.pipeline.json
}
resource "aws_iam_role" "pipeline" {
  name = "${var.prefix}-pipeline"
  assume_role_policy = jsonencode({
    Version = "2012-10-17",
    Statement = [{ Effect = "Allow", Action = "sts:AssumeRole",
                   Principal = { Service = "ec2.amazonaws.com" } }]
  })
}
resource "aws_iam_role_policy_attachment" "pipeline" {
  role       = aws_iam_role.pipeline.name
  policy_arn = aws_iam_policy.pipeline.arn
}
