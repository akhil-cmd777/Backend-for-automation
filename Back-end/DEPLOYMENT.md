# AWS Lambda Deployment Setup

This document describes how to deploy the cybersecurity automation platform to AWS Lambda using AWS SAM and ZIP packaging.

## Project Requirements Files

Each Lambda has its own `requirements.txt`:

- `api/requirements.txt`
- `report-generator/requirements.txt`
- `pdf-generator/requirements.txt`
- `notification/requirements.txt`

These define runtime dependencies per function.

## Environment Variables

Use `.env.example` as a template. Required environment variables:

- `ANTHROPIC_API_KEY` - Anthropic Claude API key
- `AWS_REGION` - AWS region (e.g. `us-east-1`)
- `DYNAMODB_TABLE` - DynamoDB table name
- `S3_BUCKET` - S3 bucket for PDF storage
- `SES_FROM_EMAIL` - SES sender email
- `TWILIO_ACCOUNT_SID` - Twilio account SID
- `TWILIO_AUTH_TOKEN` - Twilio auth token
- `WHATSAPP_NUMBER` - Twilio WhatsApp sender number
- `NOTIFICATION_EMAIL` - Default notification recipient email
- `NOTIFICATION_PHONE` - Default WhatsApp recipient phone number
- `JWT_SECRET` - JWT signing secret for admin auth
- `JWT_ALGORITHM` - JWT algorithm (`HS256`)
- `JWT_ACCESS_TOKEN_EXPIRE_MINUTES` - Token expiry in minutes
- `ADMIN_USERNAME` - Admin username for login
- `ADMIN_PASSWORD` - Admin password for login
- `PDF_GENERATOR_FUNCTION` - Name of the PDF Lambda function
- `NOTIFICATION_FUNCTION_NAME` - Name of the notification Lambda function

## DynamoDB Schema

Use a single table for reports and clients.

- Table name: `DYNAMODB_TABLE`
- Partition key: `id` (String)
- Sort key: none

Recommended item structure:

### Report item

```json
{
  "id": "<report-id>",
  "item_type": "report",
  "target": "example.com",
  "report_type": "vulnerability",
  "status": "pdf_generated",
  "created_at": "2026-04-09T00:00:00Z",
  "updated_at": "2026-04-09T00:20:00Z",
  "content": "...report text...",
  "pdf_url": "https://..."
}
```

### Client item

```json
{
  "id": "<client-id>",
  "item_type": "client",
  "name": "Security Team",
  "email": "security@example.com",
  "whatsapp_number": "+1234567890",
  "email_addresses": ["security@example.com"],
  "whatsapp_numbers": ["+1234567890"],
  "created_at": "2026-04-09T00:00:00Z"
}
```

## S3 Bucket Configuration

Create an S3 bucket for storing generated PDFs.

- Bucket name: use the value in `S3_BUCKET`
- Enable server-side encryption (SSE-S3 or SSE-KMS)
- Enable versioning for auditability
- Optionally configure lifecycle rules for `reports/` objects

## IAM Roles and Permissions

### API Lambda Role

Allow:

- `dynamodb:GetItem`
- `dynamodb:PutItem`
- `dynamodb:Scan`
- `dynamodb:Query`
- `lambda:InvokeFunction`

### Report Generator Lambda Role

Allow:

- `dynamodb:GetItem`
- `dynamodb:PutItem`
- `dynamodb:Scan`
- `dynamodb:Query`
- `lambda:InvokeFunction` (for invoking `pdf-generator`)

### PDF Generator Lambda Role

Allow:

- `dynamodb:GetItem`
- `dynamodb:PutItem`
- `dynamodb:Scan`
- `dynamodb:Query`
- `s3:PutObject`
- `s3:PutObjectAcl`

### Notification Lambda Role

Allow:

- `dynamodb:GetItem`
- `dynamodb:PutItem`
- `dynamodb:Scan`
- `dynamodb:Query`

### Sample IAM Policy Fragment

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "dynamodb:GetItem",
        "dynamodb:PutItem",
        "dynamodb:Scan",
        "dynamodb:Query"
      ],
      "Resource": "arn:aws:dynamodb:${AWS::Region}:${AWS::AccountId}:table/${DYNAMODB_TABLE}"
    },
    {
      "Effect": "Allow",
      "Action": [
        "lambda:InvokeFunction"
      ],
      "Resource": [
        "arn:aws:lambda:${AWS::Region}:${AWS::AccountId}:function:pdf-generator",
        "arn:aws:lambda:${AWS::Region}:${AWS::AccountId}:function:notification"
      ]
    }
  ]
}
```

## API Gateway Setup for FastAPI

Use AWS SAM to expose the FastAPI Lambda through API Gateway.

- Define an `Api` event source for the `api` Lambda
- Allow proxy routing with `/{proxy+}` and `ANY` method
- Use `Mangum` in `api/main.py` to adapt FastAPI to Lambda

The existing `template.yaml` already configures API Gateway for the `api` function.

## ZIP Packaging Instructions

For each Lambda, build a deployment package containing dependencies and code.

### Example for `api`

```powershell
cd g:\sush_test\api
mkdir build
pip install -r requirements.txt -t build\
Copy-Item -Path main.py -Destination build\
Copy-Item -Recurse -Path routes,services,utils -Destination build\
Copy-Item -Path ..\shared -Destination build\
cd build
Compress-Archive -Path * -DestinationPath ..\api.zip
```

### Example for `report-generator`

```powershell
cd g:\sush_test\report-generator
mkdir build
pip install -r requirements.txt -t build\
Copy-Item -Path main.py -Destination build\
Copy-Item -Recurse -Path services,utils -Destination build\
Copy-Item -Path ..\shared -Destination build\
cd build
Compress-Archive -Path * -DestinationPath ..\report-generator.zip
```

### Example for `pdf-generator`

```powershell
cd g:\sush_test\pdf-generator
mkdir build
pip install -r requirements.txt -t build\
Copy-Item -Path main.py -Destination build\
Copy-Item -Recurse -Path services,utils -Destination build\
Copy-Item -Path ..\shared -Destination build\
cd build
Compress-Archive -Path * -DestinationPath ..\pdf-generator.zip
```

### Example for `notification`

```powershell
cd g:\sush_test\notification
mkdir build
pip install -r requirements.txt -t build\
Copy-Item -Path main.py -Destination build\
Copy-Item -Recurse -Path services,utils -Destination build\
Copy-Item -Path ..\shared -Destination build\
cd build
Compress-Archive -Path * -DestinationPath ..\notification.zip
```

> Note: For Linux/macOS use `zip -r ../api.zip .` instead of `Compress-Archive`.

## SAM Deployment Guide

1. Install SAM CLI: `pip install aws-sam-cli` or download from AWS.
2. Validate template:
   ```bash
   sam validate --template-file template.yaml
   ```
3. Build all functions:
   ```bash
   sam build --template-file template.yaml
   ```
4. Deploy with guided mode:
   ```bash
   sam deploy --guided --template-file template.yaml --stack-name cybersecurity-platform --capabilities CAPABILITY_IAM
   ```
5. Set environment variables in the SAM configuration or Lambda console if not embedded in the template.

## Alternative Manual Deployment

1. Create Lambda functions in the AWS Console.
2. Upload the ZIP package for each function.
3. Set the handler to `main.lambda_handler` for non-API lambdas and `main.handler` for the API function.
4. Configure environment variables for each function.
5. Attach IAM roles with the permissions described above.
6. Create an API Gateway REST API with a proxy resource and integrate it with the API Lambda.

## EventBridge Schedule

Use the following cron expression in EventBridge:

- `cron(0 0 * * ? *)` — triggers every day at midnight UTC

This is already configured in `template.yaml` for `ReportGeneratorFunction`.

## Final Notes

- Use `AWS_REGION`, `DYNAMODB_TABLE`, and `S3_BUCKET` consistently across all functions.
- `PDF_GENERATOR_FUNCTION` and `NOTIFICATION_FUNCTION_NAME` must match deployed Lambda names.
- Keep `JWT_SECRET` secure and rotate it when needed.
- Use on-demand DynamoDB capacity or provisioned capacity depending on load.
