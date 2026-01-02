output "dynamodb_events_table" {
  description = "DynamoDB Events Table Name"
  value       = aws_dynamodb_table.events.name
}

output "dynamodb_resources_table" {
  description = "DynamoDB Resources Table Name"
  value       = aws_dynamodb_table.resources.name
}

output "dynamodb_costs_table" {
  description = "DynamoDB Costs Table Name"
  value       = aws_dynamodb_table.costs.name
}

output "cloudtrail_bucket" {
  description = "CloudTrail S3 Bucket Name"
  value       = var.enable_cloudtrail ? aws_s3_bucket.cloudtrail_logs[0].id : null
}

output "lambda_function_name" {
  description = "Event Processor Lambda Function Name"
  value       = aws_lambda_function.event_processor.function_name
}

output "sns_topic_arn" {
  description = "SNS Topic ARN for alerts"
  value       = var.enable_sns_notifications ? aws_sns_topic.alerts[0].arn : null
}
