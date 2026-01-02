# IAM Role para Lambda

resource "aws_iam_role" "lambda_event_processor" {
  name = "${var.project_name}-lambda-event-processor"
  
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      }
    ]
  })
}

resource "aws_iam_role_policy" "lambda_event_processor" {
  name = "${var.project_name}-lambda-event-processor-policy"
  role = aws_iam_role.lambda_event_processor.id
  
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "arn:aws:logs:*:*:*"
      },
      {
        Effect = "Allow"
        Action = [
          "dynamodb:PutItem",
          "dynamodb:GetItem",
          "dynamodb:Query",
          "dynamodb:Scan"
        ]
        Resource = [
          aws_dynamodb_table.events.arn,
          "${aws_dynamodb_table.events.arn}/*"
        ]
      },
      {
        Effect = "Allow"
        Action = [
          "sns:Publish"
        ]
        Resource = var.enable_sns_notifications ? aws_sns_topic.alerts[0].arn : "*"
      }
    ]
  })
}

# Lambda Function

resource "aws_lambda_function" "event_processor" {
  filename         = "${path.module}/../../lambdas/event_processor.zip"
  function_name    = "${var.project_name}-event-processor"
  role            = aws_iam_role.lambda_event_processor.arn
  handler         = "handler.lambda_handler"
  source_code_hash = fileexists("${path.module}/../../lambdas/event_processor.zip") ? filebase64sha256("${path.module}/../../lambdas/event_processor.zip") : null
  runtime         = "python3.11"
  timeout         = 60
  memory_size     = 256
  
  environment {
    variables = {
      DYNAMODB_EVENTS_TABLE = aws_dynamodb_table.events.name
      SNS_TOPIC_ARN        = var.enable_sns_notifications ? aws_sns_topic.alerts[0].arn : ""
    }
  }
  
  tags = {
    Name = "${var.project_name}-event-processor"
  }
}

# CloudWatch Log Group

resource "aws_cloudwatch_log_group" "lambda_event_processor" {
  name              = "/aws/lambda/${aws_lambda_function.event_processor.function_name}"
  retention_in_days = 30
}

# EventBridge Rule

resource "aws_cloudwatch_event_rule" "cloudtrail_events" {
  name        = "${var.project_name}-cloudtrail-events"
  description = "Capture CloudTrail events"
  
  event_pattern = jsonencode({
    source      = ["aws.ec2", "aws.rds", "aws.s3", "aws.lambda", "aws.dynamodb", "aws.ecs", "aws.eks"]
    detail-type = ["AWS API Call via CloudTrail"]
  })
}

resource "aws_cloudwatch_event_target" "lambda" {
  rule      = aws_cloudwatch_event_rule.cloudtrail_events.name
  target_id = "EventProcessorLambda"
  arn       = aws_lambda_function.event_processor.arn
}

resource "aws_lambda_permission" "allow_eventbridge" {
  statement_id  = "AllowExecutionFromEventBridge"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.event_processor.function_name
  principal     = "events.amazonaws.com"
  source_arn    = aws_cloudwatch_event_rule.cloudtrail_events.arn
}
