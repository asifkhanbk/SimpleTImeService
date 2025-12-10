# Simple Time Service

A lightweight, containerized web service that returns the current UTC timestamp and the client's IP address. Built with Python/Flask, containerized with Docker, and deployed on AWS ECS Fargate via Terraform with a complete CI/CD pipeline using GitHub Actions.

## Overview

This project demonstrates:
- **Application**: A simple Flask-based HTTP service with health checks
- **Containerization**: Docker image built and pushed to Docker Hub
- **Infrastructure as Code**: Terraform configuration for AWS ECS Fargate deployment
- **CI/CD Pipeline**: GitHub Actions workflow for automated build, push, and deployment

---

## Project Structure

```
SimpleTImeService/
├── simple_time_service/           # Application package
│   ├── __init__.py
│   └── main.py                    # Flask app with /health and / endpoints
├── terraform/                     # Infrastructure as Code
│   ├── providers.tf              # AWS provider configuration
│   ├── main.tf                   # VPC, ECS, ALB, security groups, IAM
│   ├── variables.tf              # Input variables with defaults
│   ├── outputs.tf                # Output values (ALB DNS, etc.)
│   ├── terraform.tfvars          # Default variable values
│   └── README.md                 # Detailed Terraform documentation
├── .github/
│   └── workflows/
│       └── ci-cd.yml             # GitHub Actions CI/CD pipeline
├── Dockerfile                     # Multi-stage Docker build
├── requirements.txt              # Python dependencies (Flask, Gunicorn)
├── gunicorn.conf.py             # Gunicorn configuration with logging
├── .gitignore                    # Git ignore rules (Python, Terraform, Docker)
└── README.md                     # This file
```

---

## Application Details

### What It Does

The Simple Time Service exposes two HTTP endpoints:

#### 1. Get Current Time
**Endpoint:** `GET /`

Returns the current UTC timestamp and the client's IP address.

**Response:**
```json
{
  "timestamp": "2025-12-10T15:30:45.123456Z",
  "ip": "203.0.113.5"
}
```

**Status:** `200 OK`

#### 2. Health Check
**Endpoint:** `GET /health`

Returns the service health status. Used by the ALB to verify task health.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2025-12-10T15:30:45.123456Z",
  "service": "SimpleTimeService"
}
```

**Status:** `200 OK`

### Technology Stack

- **Language**: Python 3.12
- **Web Framework**: Flask 3.0.3
- **Application Server**: Gunicorn 22.0.0
- **Containerization**: Docker
- **Base Image**: `python:3.12-slim`

### Running Locally

#### Option 1: Development Mode (Flask)

```bashmake 
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run Flask development server
python -m flask --app simple_time_service.main run
```

Visit `http://localhost:5000`

#### Option 2: Production Mode (Gunicorn)

```bash
# Install dependencies
pip install -r requirements.txt

# Run Gunicorn
gunicorn --bind 0.0.0.0:8000 --workers 2 simple_time_service.main:app
```

Visit `http://localhost:8000`

#### Option 3: Docker

```bash
# Build image
docker build -t simple-time-service:latest .

# Run container
docker run -p 8000:8000 simple-time-service:latest

# Test
curl http://localhost:8000/
```

### Key Features

- ✅ Accurate UTC timestamp (ISO 8601 format with 'Z' suffix)
- ✅ IP detection (handles proxies via X-Forwarded-For header with optional ProxyFix)
- ✅ Health check endpoint (for load balancer/Kubernetes monitoring)
- ✅ Comprehensive error handling (JSON responses for all errors)
- ✅ CloudWatch logging (all logs streamed to `/ecs/simple-time-service`)
- ✅ Non-root user execution (runs as `appuser` in container)
- ✅ Minimal image size (based on `python:3.12-slim`)

---

## Terraform Infrastructure

### Architecture

The Terraform configuration creates a complete, production-ready AWS infrastructure:

- **VPC**: Custom VPC with CIDR `10.0.0.0/16`
- **Public Subnets**: 2 subnets across 2 AZs (for ALB)
- **Private Subnets**: 2 subnets across 2 AZs (for ECS tasks)
- **NAT Gateway**: Enables outbound internet access from private subnets
- **Internet Gateway**: Enables inbound/outbound traffic for ALB
- **Application Load Balancer**: Routes HTTP traffic to ECS tasks
- **ECS Fargate Cluster**: Serverless container orchestration
- **Auto-Scaling**: CPU (70%) and memory (80%) based scaling

### Prerequisites

1. **AWS Account** with appropriate IAM permissions
2. **Terraform** >= 1.0
3. **AWS CLI** configured with credentials
4. **Docker Image** pushed to Docker Hub (`docker.io/asifkhanbk/simpe-time-service:latest`)

### AWS Authentication

Before running Terraform, authenticate to AWS using one of these methods:

#### Option 1: AWS CLI Profile

```bash
aws configure --profile myprofile
export AWS_PROFILE=myprofile
```

#### Option 2: Environment Variables

```bash
export AWS_ACCESS_KEY_ID=<your-access-key>
export AWS_SECRET_ACCESS_KEY=<your-secret-key>
export AWS_REGION=us-east-1
```

#### Option 3: AWS SSO

```bash
aws configure sso
aws sso login --profile myprofile
export AWS_PROFILE=myprofile
```

### Deployment Steps

1. **Ensure Docker image is pushed to Docker Hub:**

```bash
docker build -t simple-time-service:latest .
docker tag simple-time-service:latest asifkhanbk/simpe-time-service:latest
docker push asifkhanbk/simpe-time-service:latest
```make 

2. **Navigate to Terraform directory:**

```bash
cd terraform/
```

3. **Initialize Terraform:**

```bash
terraform init
```

4. **Review the plan:**

```bash
terraform plan
```

5. **Apply the configuration:**

```bash
terraform apply
```

Type `yes` to confirm. This typically takes **5-10 minutes**.

6. **Retrieve the ALB DNS name:**

After successful apply, Terraform outputs:

```
Outputs:

alb_dns_name = "simple-time-service-alb-1234567890.us-east-1.elb.amazonaws.com"
alb_url = "http://simple-time-service-alb-1234567890.us-east-1.elb.amazonaws.com"
```

### Testing the Deployment

Once infrastructure is deployed, test the service:

```bash
# Get current time and IP
curl http://<alb-dns-name>/

# Expected response:
# {"timestamp":"2025-12-10T15:30:45.123456Z","ip":"203.0.113.5"}

# Health check
curl http://<alb-dns-name>/health

# Expected response:
# {"status":"healthy","timestamp":"2025-12-10T15:30:45.123456Z","service":"SimpleTimeService"}
```

### Monitoring

View ECS task logs in CloudWatch:

```bash
aws logs tail /ecs/simple-time-service --follow
```

Or navigate to CloudWatch Logs in the AWS Console.

### Scaling

Adjust the number of running tasks:

```bash
terraform apply -var="desired_task_count=3" -var="max_task_count=6"
```

### Cleanup

To destroy all resources and stop incurring charges:

```bash
terraform destroy
```

Type `yes` to confirm.

### Cost Estimate

With default settings (2 Fargate tasks, 256 CPU, 512 MB memory):

- ECS Fargate: ~$15–30/month
- NAT Gateway: ~$45/month
- ALB: ~$16/month
- **Total**: ~$76–91/month

To reduce costs, set `desired_task_count=1` or destroy when not in use.

### Terraform Variables

Key variables (defaults in `terraform.tfvars`):

| Variable | Default | Description |
|----------|---------|-------------|
| `aws_region` | `us-east-1` | AWS region |
| `project_name` | `simple-time-service` | Project name for resource naming |
| `environment` | `dev` | Environment (dev/staging/prod) |
| `container_image` | `docker.io/asifkhanbk/simpe-time-service` | Docker image URI |
| `container_image_tag` | `latest` | Docker image tag |
| `desired_task_count` | `2` | Desired number of ECS tasks |
| `max_task_count` | `4` | Max tasks for auto-scaling |

For more details, see [terraform/README.md](terraform/README.md).

---

## CI/CD Pipeline (GitHub Actions)

A GitHub Actions workflow automatically:

1. **Builds** the Docker image
2. **Pushes** to Docker Hub (with `latest` and commit SHA tags)
3. **Deploys** infrastructure via Terraform

### Workflow Configuration

File: `.github/workflows/ci-cd.yml`

**Triggers:**
- Push to `main` branch
- Manual dispatch (workflow_dispatch)

**Jobs:**
1. **build_and_push**: Builds Docker image and pushes to Docker Hub
2. **terraform_deploy**: Deploys infrastructure using Terraform

### GitHub Secrets Required

Set these in your GitHub repository settings (`Settings > Secrets and variables > Actions`):

- `DOCKERHUB_USERNAME` — Your Docker Hub username
- `DOCKERHUB_TOKEN` — Docker Hub access token (or password)
- `AWS_ACCESS_KEY_ID` — AWS IAM access key
- `AWS_SECRET_ACCESS_KEY` — AWS IAM secret key
- `AWS_REGION` — AWS region (e.g., `us-east-1`)

### Setting Up Secrets

1. Go to your GitHub repository
2. Click `Settings` → `Secrets and variables` → `Actions`
3. Click `New repository secret`
4. Add each secret with its value

### Manual Trigger

To manually run the workflow:

1. Go to `Actions` tab
2. Click `CI/CD - Build, Push Docker, Terraform Deploy`
3. Click `Run workflow`
4. Select branch (`main`) and click `Run workflow`

### Workflow Behavior

- **On push to main**:
  - Builds Docker image with tags: `latest` and `<commit-sha>`
  - Pushes both tags to Docker Hub
  - Runs `terraform plan`
  - Runs `terraform apply` (auto-approved)

- **Security**:
  - Credentials are securely injected from GitHub Secrets
  - No credentials stored in code or workflow file
  - State file stored locally (recommended: use S3 backend for team workflows)

---

## Getting Started (Quick Start)

### 1. Clone the Repository

```bash
git clone https://github.com/asifkhanbk/SimpleTImeService.git
cd SimpleTImeService
```

### 2. Build and Push Docker Image

```bash
docker build -t simple-time-service:latest .
docker tag simple-time-service:latest asifkhanbk/simpe-time-service:latest
docker push asifkhanbk/simpe-time-service:latest
```

### 3. Deploy Infrastructure

```bash
cd terraform/
terraform init
terraform plan
terraform apply
```

### 4. Access the Service

```bash
# Get ALB DNS from Terraform outputs
curl http://<alb-dns-name>/
```

### 5. (Optional) Set Up GitHub Actions

1. Push code to GitHub
2. Add GitHub Secrets (DOCKERHUB_USERNAME, DOCKERHUB_TOKEN, AWS_*)
3. On next push to `main`, CI/CD pipeline runs automatically

---

## Troubleshooting

### Docker Image Not Found

**Error**: `ResourceNotFoundException: Error response from daemon: image not found`

**Solution**:
- Ensure image is pushed to Docker Hub with correct name
- Update `container_image` in `terraform.tfvars` to match your image URI
- Verify: `docker pull docker.io/asifkhanbk/simpe-time-service:latest`

### ALB Returns 502 Bad Gateway

**Cause**: ECS tasks are not healthy

**Solution**:
- Check CloudWatch logs: `aws logs tail /ecs/simple-time-service --follow`
- Verify security group rules allow traffic from ALB to tasks
- Check task is pulling image correctly (may take 2-3 minutes)

### Terraform Apply Fails

**Solution**:
- Run `terraform plan` to see detailed error
- Ensure AWS credentials are configured correctly
- Check AWS account limits (VPCs, subnets, etc.)

### Inconsistent Final Plan Error

**Solution**:
- This has been fixed in the current code (removed `timestamp()` from provider tags)
- If you see this, run `terraform destroy` and `terraform apply` again

---

## Security Considerations

- ✅ ECS tasks run in **private subnets** (no public IPs)
- ✅ NAT Gateway handles **outbound internet access**
- ✅ **Non-root user** (appuser) in container
- ✅ **Security groups** restrict traffic to ALB only
- ✅ **No credentials** in code or `.tfvars` (use GitHub Secrets / AWS profiles)
- ⚠️ For production: use S3 + DynamoDB for Terraform state backend
- ⚠️ For production: enable `enable_deletion_protection` on ALB
- ⚠️ For production: use HTTPS with ACM certificates

---


