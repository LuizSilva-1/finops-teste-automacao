# AWS Configuration
aws_region  = "us-east-1"
aws_profile = "labfinops"

# Environment
environment  = "production"
project_name = "finops"

# CloudTrail Configuration
enable_cloudtrail            = true
cloudtrail_s3_retention_days = 90

# DynamoDB Configuration
dynamodb_billing_mode = "PAY_PER_REQUEST"

# SNS Notifications
enable_sns_notifications = true
notification_email       = ""  # Adicione seu email aqui se quiser receber notificações
