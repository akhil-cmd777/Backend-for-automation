# Cybersecurity Automation Platform

A production-grade cloud-native platform for cybersecurity automation using microservices architecture on AWS Lambda.

## Architecture

- **API (FastAPI)**: Main API gateway for admin workflows, JWT auth, client CRUD, report retrieval, and manual report dispatch
- **Report Generator**: Scrapes cybersecurity data from 10+ sources, filters for high-impact threats in last 24 hours, generates AI-powered threat intelligence reports with TLP, and invokes PDF generation Lambda directly
- **PDF Generator**: Converts reports to professional PDF using WeasyPrint, uploads to S3, and updates DynamoDB
- **Notification**: Sends notifications via email (SES) and WhatsApp on manual API request

## API Features

- `POST /login` — admin authentication returning JWT
- `GET /reports` — list reports
- `GET /reports/{id}` — fetch report details
- `POST /clients` — create notification clients
- `GET /clients` — list stored clients
- `POST /send-report` — manually trigger report generation

## Project Structure

```
.
├── api/
│   ├── main.py              # FastAPI app and Lambda handler
│   ├── services/
│   │   └── api_service.py   # API business logic
│   ├── utils/
│   └── requirements.txt
├── report-generator/
│   ├── main.py              # Lambda handler
│   ├── services/
│   │   ├── scraper.py        # Data scraping service
│   │   └── ai_service.py     # AI report generation
│   ├── utils/
│   └── requirements.txt
├── pdf-generator/
│   ├── main.py              # Lambda handler
│   ├── services/
│   │   └── pdf_service.py   # PDF generation with WeasyPrint
│   ├── utils/
│   └── requirements.txt
├── notification/
│   ├── main.py              # Lambda handler
│   ├── services/
│   │   └── notification_service.py # Notification logic
│   ├── utils/
│   └── requirements.txt
├── shared/                  # Common utilities
│   ├── config.py
│   ├── logging.py
│   ├── database.py
│   ├── storage.py
│   ├── ai.py
│   └── messaging.py
├── .env.example             # Environment variables template
└── README.md
```

## Tech Stack

- Backend: Python FastAPI
- Deployment: AWS Lambda (Mangum for FastAPI)
- Database: DynamoDB
- Storage: S3
- Scheduler: EventBridge
- AI: Anthropic Claude API
- Messaging: AWS SES + WhatsApp API

## Deployment Docs

- `template.yaml` — AWS SAM configuration for Lambda functions, EventBridge schedule, API Gateway, and IAM policies
- `DEPLOYMENT.md` — packaging instructions, environment variables, IAM roles, S3 configuration, and DynamoDB schema
- `package_project.py` — local ZIP packaging script for the full project

## Packaging the Project

Use `package_project.py` to create a ZIP-ready artifact for the full repository.

### Python packaging script

```bash
python package_project.py
```

### Bash ZIP command

From the repository root:

```bash
zip -r cybersecurity-platform.zip . -x "*/__pycache__/*" "*.pyc" "*.pyo"
```

## Setup

1. Install dependencies: `pip install -r requirements.txt` (in each service directory)
2. Set environment variables (see .env.example)
3. Deploy to AWS Lambda using SAM or CDK

## Local Development Setup

### Prerequisites

- **Python 3.11+**: Download from [python.org](https://python.org)
- **AWS CLI**: Install from [aws.amazon.com/cli](https://aws.amazon.com/cli/)
- **AWS SAM CLI**: Install from [docs.aws.amazon.com/serverless-application-model](https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/serverless-sam-cli-install.html)
- **Docker**: Required for SAM local testing (download from [docker.com](https://docker.com))
- **LocalStack** (optional): For full local AWS services simulation

### 1. Project Setup

1. Download and extract the project ZIP file to your local machine.
2. Open a terminal and navigate to the project directory:
   ```bash
   cd path/to/cybersecurity-platform
   ```

### 2. Create Virtual Environment

Create and activate a Python virtual environment:

**Windows (PowerShell):**
```powershell
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

Install the API dependencies:
```bash
pip install -r api/requirements.txt
```

For Lambda functions, dependencies are included in their respective `requirements.txt` files and will be handled by SAM during local testing.

### 4. Environment Configuration

1. Copy the environment template:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your actual values:
   - **ANTHROPIC_API_KEY**: Your Anthropic Claude API key
   - **AWS_REGION**: Your preferred AWS region (e.g., `us-east-1`)
   - **SES_FROM_EMAIL**: Verified SES email address
   - **TWILIO_ACCOUNT_SID/AUTH_TOKEN/WHATSAPP_NUMBER**: Twilio credentials
   - **JWT_SECRET**: A secure random string for JWT tokens
   - **ADMIN_USERNAME/PASSWORD**: Credentials for API access

   **Note**: For local development, you can use placeholder values, but Lambda functions will need real credentials when deployed.

### 5. Run FastAPI Locally

Start the FastAPI server:
```bash
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

- **API Documentation**: Visit `http://localhost:8000/docs` for interactive Swagger UI
- **Health Check**: `http://localhost:8000/` (GET)

### 6. Test Lambda Functions Locally

Use AWS SAM CLI to test Lambda functions locally:

1. **Build the SAM application**:
   ```bash
   sam build
   ```

2. **Test Report Generator**:
   ```bash
   sam local invoke ReportGeneratorFunction -e events/report-generator-event.json
   ```

3. **Test PDF Generator**:
   ```bash
   sam local invoke PdfGeneratorFunction -e events/pdf-generator-event.json
   ```

4. **Test Notification Service**:
   ```bash
   sam local invoke NotificationFunction -e events/notification-event.json
   ```

**Note**: Create `events/` directory with sample event files if needed. For local testing without full AWS services, consider using LocalStack.

### 7. LocalStack Setup (Optional)

For full local AWS services simulation:

1. Install LocalStack:
   ```bash
   pip install localstack
   ```

2. Start LocalStack:
   ```bash
   localstack start
   ```

3. Configure AWS CLI to use LocalStack:
   ```bash
   aws configure --profile localstack
   # Endpoint URL: http://localhost:4566
   # Access Key: test
   # Secret Key: test
   # Region: us-east-1
   ```

4. Set environment variables to use LocalStack endpoints in your `.env` file.

### 8. Testing the Full Flow

1. **Authenticate**: Use `/auth/login` endpoint to get JWT token
2. **Add Clients**: POST to `/clients` with notification details
3. **Trigger Report**: POST to `/reports/send` (requires JWT auth)
4. **Monitor Logs**: Check terminal output for Lambda execution logs

## Environment Variables

- `ANTHROPIC_API_KEY`: Claude API key
- `AWS_REGION`: AWS region
- `DYNAMODB_TABLE`: DynamoDB table name
- `S3_BUCKET`: S3 bucket for PDFs
- `SES_FROM_EMAIL`: Sender email for SES
- `TWILIO_ACCOUNT_SID`: Twilio account SID
- `TWILIO_AUTH_TOKEN`: Twilio auth token
- `WHATSAPP_NUMBER`: WhatsApp number
- `NOTIFICATION_EMAIL`: Email for notifications
- `NOTIFICATION_PHONE`: Phone for WhatsApp notifications

## Deployment

Use AWS SAM or CDK for deployment. Each service is a separate Lambda function.