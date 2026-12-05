output "api_gateway_url" {
  description = "URL base de API Gateway HTTP"
  value       = aws_apigatewayv2_stage.prod.invoke_url
}

output "rds_endpoint" {
  description = "Endpoint de la instancia RDS PostgreSQL"
  value       = aws_db_instance.coworking_db.endpoint
}

output "sqs_queue_url" {
  description = "URL de la cola principal SQS catalog-events"
  value       = aws_sqs_queue.catalog_events.url
}

output "sqs_dlq_url" {
  description = "URL de la Dead Letter Queue catalog-events-dlq"
  value       = aws_sqs_queue.catalog_events_dlq.url
}

output "catalog_lambda_arn" {
  description = "ARN de catalog-lambda"
  value       = aws_lambda_function.catalog_lambda.arn
}

output "consumer_lambda_arn" {
  description = "ARN de consumer-lambda"
  value       = aws_lambda_function.consumer_lambda.arn
}

output "ai_lambda_arn" {
  description = "ARN de ai-service-lambda"
  value       = aws_lambda_function.ai_service_lambda.arn
}
