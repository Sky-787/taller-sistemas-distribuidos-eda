data "archive_file" "catalog_lambda_zip" {
  type        = "zip"
  source_dir  = "${path.module}/../lambda-catalog"
  output_path = "${path.module}/.build/catalog-lambda.zip"
}

data "archive_file" "consumer_lambda_zip" {
  type        = "zip"
  source_dir  = "${path.module}/../lambda-consumer"
  output_path = "${path.module}/.build/consumer-lambda.zip"
}

data "archive_file" "ai_lambda_zip" {
  type        = "zip"
  source_dir  = "${path.module}/../ai_service"
  output_path = "${path.module}/.build/ai-lambda.zip"
}

resource "aws_lambda_function" "catalog_lambda" {
  function_name    = "catalog-lambda"
  role             = aws_iam_role.lambda_exec.arn
  handler          = "handler.lambda_handler"
  runtime          = "python3.11"
  timeout          = 15
  memory_size      = 256
  filename         = data.archive_file.catalog_lambda_zip.output_path
  source_code_hash = data.archive_file.catalog_lambda_zip.output_base64sha256

  tracing_config {
    mode = "Active"
  }

  environment {
    variables = {
      EVENT_BUS_NAME = "default"
      LOG_LEVEL      = "INFO"
    }
  }
}

resource "aws_lambda_function" "consumer_lambda" {
  function_name    = "consumer-lambda"
  role             = aws_iam_role.lambda_exec.arn
  handler          = "handler.lambda_handler"
  runtime          = "python3.11"
  timeout          = 15
  memory_size      = 256
  filename         = data.archive_file.consumer_lambda_zip.output_path
  source_code_hash = data.archive_file.consumer_lambda_zip.output_base64sha256

  tracing_config {
    mode = "Active"
  }

  environment {
    variables = {
      ORDERS_SERVICE_URL = var.orders_service_url
      LOG_LEVEL          = "INFO"
    }
  }
}

resource "aws_lambda_function" "ai_service_lambda" {
  function_name    = "ai-service-lambda"
  role             = aws_iam_role.lambda_exec.arn
  handler          = "openai_client.recommend_space"
  runtime          = "python3.11"
  timeout          = 30
  memory_size      = 512
  filename         = data.archive_file.ai_lambda_zip.output_path
  source_code_hash = data.archive_file.ai_lambda_zip.output_base64sha256

  tracing_config {
    mode = "Active"
  }
}

resource "aws_apigatewayv2_api" "coworking_api" {
  name          = "${var.project_name}-http-api"
  protocol_type = "HTTP"
}

resource "aws_apigatewayv2_stage" "prod" {
  api_id      = aws_apigatewayv2_api.coworking_api.id
  name        = "prod"
  auto_deploy = true
}

resource "aws_apigatewayv2_integration" "catalog_integration" {
  api_id                 = aws_apigatewayv2_api.coworking_api.id
  integration_type       = "AWS_PROXY"
  integration_uri        = aws_lambda_function.catalog_lambda.invoke_arn
  payload_format_version = "2.0"
}

resource "aws_apigatewayv2_route" "catalog_route" {
  api_id    = aws_apigatewayv2_api.coworking_api.id
  route_key = "ANY /catalog/{proxy+}"
  target    = "integrations/${aws_apigatewayv2_integration.catalog_integration.id}"
}

resource "aws_lambda_permission" "apigw_catalog" {
  statement_id  = "AllowAPIGatewayInvokeCatalog"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.catalog_lambda.function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_apigatewayv2_api.coworking_api.execution_arn}/*/*"
}
