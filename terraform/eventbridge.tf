resource "aws_sqs_queue" "catalog_events_dlq" {
  name                      = "catalog-events-dlq"
  message_retention_seconds = 1209600
}

resource "aws_sqs_queue" "catalog_events" {
  name                       = "catalog-events"
  visibility_timeout_seconds = 90
  redrive_policy = jsonencode({
    deadLetterTargetArn = aws_sqs_queue.catalog_events_dlq.arn
    maxReceiveCount     = 3
  })
}

resource "aws_sqs_queue_policy" "allow_eventbridge" {
  queue_url = aws_sqs_queue.catalog_events.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "events.amazonaws.com" }
      Action    = "sqs:SendMessage"
      Resource  = aws_sqs_queue.catalog_events.arn
    }]
  })
}

resource "aws_cloudwatch_event_rule" "space_changed" {
  name        = "SpaceChangedRule"
  description = "Captura eventos SpaceChanged del catálogo y los envía a SQS"

  event_pattern = jsonencode({
    source      = ["coworking.catalog"]
    detail-type = ["SpaceChanged"]
  })
}

resource "aws_cloudwatch_event_target" "sqs_target" {
  rule      = aws_cloudwatch_event_rule.space_changed.name
  target_id = "CatalogEventsQueueTarget"
  arn       = aws_sqs_queue.catalog_events.arn
}

resource "aws_lambda_event_source_mapping" "sqs_to_consumer" {
  event_source_arn                   = aws_sqs_queue.catalog_events.arn
  function_name                      = aws_lambda_function.consumer_lambda.arn
  batch_size                         = 10
  function_response_types            = ["ReportBatchItemFailures"]
}
