# DynamoDB Tables

resource "aws_dynamodb_table" "events" {
  name           = "${var.project_name}-events"
  billing_mode   = var.dynamodb_billing_mode
  hash_key       = "event_id"
  range_key      = "event_time"
  
  attribute {
    name = "event_id"
    type = "S"
  }
  
  attribute {
    name = "event_time"
    type = "S"
  }
  
  attribute {
    name = "resource_type"
    type = "S"
  }
  
  attribute {
    name = "user_name"
    type = "S"
  }
  
  ttl {
    attribute_name = "ttl"
    enabled        = true
  }
  
  global_secondary_index {
    name            = "ResourceTypeIndex"
    hash_key        = "resource_type"
    range_key       = "event_time"
    projection_type = "ALL"
  }
  
  global_secondary_index {
    name            = "UserNameIndex"
    hash_key        = "user_name"
    range_key       = "event_time"
    projection_type = "ALL"
  }
  
  point_in_time_recovery {
    enabled = true
  }
  
  server_side_encryption {
    enabled = true
  }
  
  tags = {
    Name = "${var.project_name}-events"
  }
}

resource "aws_dynamodb_table" "resources" {
  name           = "${var.project_name}-resources"
  billing_mode   = var.dynamodb_billing_mode
  hash_key       = "resource_id"
  
  attribute {
    name = "resource_id"
    type = "S"
  }
  
  attribute {
    name = "resource_type"
    type = "S"
  }
  
  global_secondary_index {
    name            = "ResourceTypeIndex"
    hash_key        = "resource_type"
    projection_type = "ALL"
  }
  
  point_in_time_recovery {
    enabled = true
  }
  
  server_side_encryption {
    enabled = true
  }
  
  tags = {
    Name = "${var.project_name}-resources"
  }
}

resource "aws_dynamodb_table" "costs" {
  name           = "${var.project_name}-costs"
  billing_mode   = var.dynamodb_billing_mode
  hash_key       = "date"
  range_key      = "service"
  
  attribute {
    name = "date"
    type = "S"
  }
  
  attribute {
    name = "service"
    type = "S"
  }
  
  ttl {
    attribute_name = "ttl"
    enabled        = true
  }
  
  point_in_time_recovery {
    enabled = true
  }
  
  server_side_encryption {
    enabled = true
  }
  
  tags = {
    Name = "${var.project_name}-costs"
  }
}
