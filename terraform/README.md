# Simple Time Service - Terraform Infrastructure

This directory contains Terraform configuration to deploy the **Simple Time Service** application on AWS ECS Fargate with a complete networking setup, including VPC, subnets, NAT Gateway, Application Load Balancer, and auto-scaling.

## Architecture Overview

```
┌─────────────────────────────────────────────────────────────────────┐
│                          AWS Account (Region)                       │
├─────────────────────────────────────────────────────────────────────┤
│                                                                     │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │                        VPC (10.0.0.0/16)                    │  │
│  │                                                              │  │
│  │  ┌────────────────────────────────────────────────────────┐ │  │
│  │  │  Public Subnets (IGW-routed)                          │ │  │
│  │  │  ┌──────────────────┐      ┌──────────────────┐       │ │  │
│  │  │  │ Public Subnet 1  │      │ Public Subnet 2  │       │ │  │
│  │  │  │ (10.0.1.0/24)    │      │ (10.0.2.0/24)    │       │ │  │
│  │  │  │                  │      │                  │       │ │  │
│  │  │  │ ┌──────────────┐ │      │ ┌──────────────┐ │       │ │  │
│  │  │  │ │   ALB        │ │      │ │   ALB        │ │       │ │  │
│  │  │  │ │  (Port 80)   │ │      │ │  (Port 80)   │ │       │ │  │
│  │  │  │ └──────────────┘ │      │ └──────────────┘ │       │ │  │
│  │  │  │        └──────────────────────┬──────────────┘       │ │  │
│  │  │  │                               │                      │ │  │
│  │  │  │                          Target Group                │ │  │
│  │  │  └───────────────────────────────┼──────────────────────┘ │  │
│  │  │                                  │                        │  │
│  │  │  ┌────────────────────────────────────────────────────┐   │  │
│  │  │  │  Private Subnets (NAT-routed)                     │   │  │
│  │  │  │  ┌──────────────────┐      ┌──────────────────┐   │   │  │
│  │  │  │  │Private Subnet 1  │      │Private Subnet 2  │   │   │  │
│  │  │  │  │ (10.0.10.0/24)   │      │ (10.0.11.0/24)   │   │   │  │
│  │  │  │  │                  │      │                  │   │   │  │
│  │  │  │  │ ┌──────────────┐ │      │ ┌──────────────┐ │   │   │  │
│  │  │  │  │ │  ECS Task 1  │ │      │ │  ECS Task 2  │ │   │   │  │
│  │  │  │  │ │  :8000       │ │      │ │  :8000       │ │   │   │  │
│  │  │  │  │ └──────────────┘ │      │ └──────────────┘ │   │   │  │
│  │  │  │  │        ▲──────────────────────┬──────────   │   │   │  │
│  │  │  │  │        └──────────────────────┘ ───────     │   │   │  │
│  │  │  │  └────────────────────────────────────────────┘   │   │  │
│  │  │  │         │ NAT Gateway (10.0.1.x -> 0.0.0.0/0)     │   │  │
│  │  │  └─────────┼──────────────────────────────────────────┘   │  │
│  │  │            │                                              │  │
│  │  │         Internet                                          │  │
│  │  │        Gateway                                            │  │
│  │  │            │                                              │  │
│  │  └────────────┼──────────────────────────────────────────────┘  │
│  │               │                                                  │
│  │            (IGW)                                                 │
│  │               │                                                  │
│  └───────────────┼──────────────────────────────────────────────────┘
│                  │
│            Internet (0.0.0.0/0)
│
```

### Key Components

- **VPC**: Custom VPC with CIDR block `10.0.0.0/16`
- **Public Subnets**: Two subnets in different AZs for the ALB
- **Private Subnets**: Two subnets in different AZs for ECS tasks (no public IPs)
- **NAT Gateway**: Enables outbound internet access for private subnets (for image pulls, updates, etc.)
- **Internet Gateway**: Enables inbound/outbound internet traffic for the ALB
- **Application Load Balancer**: Routes HTTP traffic on port 80 to ECS tasks on port 8000
- **ECS Cluster**: Fargate launch type (serverless containers)
- **ECS Service**: Manages 2-4 tasks with auto-scaling based on CPU/memory
- **Auto-Scaling**: Target-tracking scaling policies for CPU (70%) and memory (80%)
- **CloudWatch Logs**: All task logs streamed to `/ecs/simple-time-service`

---

## Prerequisites

1. **AWS Account**: An active AWS account with appropriate permissions
2. **AWS CLI**: Installed and configured with credentials
3. **Terraform**: Version 1.0 or later
4. **Docker Image**: The `simple-time-service` Docker image built and available:
   - Pushed to Docker Hub (`docker.io/asifkhanbk/simpe-time-service:latest`)

---

## AWS Authentication Setup

Before running Terraform, authenticate to AWS using one of the following methods:

### Option 1: AWS CLI with Named Profile

```bash
# Configure a named profile (e.g., "myprofile")
aws configure --profile myprofile

# When running Terraform, use the profile
export AWS_PROFILE=myprofile
terraform apply
```

### Option 2: Environment Variables

```bash
export AWS_ACCESS_KEY_ID=<your-access-key>
export AWS_SECRET_ACCESS_KEY=<your-secret-key>
export AWS_REGION=us-east-1
terraform apply
```

### Option 3: AWS SSO

```bash
# Configure SSO in AWS CLI
aws configure sso

# Log in via SSO
aws sso login --profile myprofile

# Use the profile with Terraform
export AWS_PROFILE=myprofile
terraform apply
```

### Option 4: IAM Role (when running on EC2/ECS/Lambda)

If running Terraform from within AWS (e.g., EC2 instance), attach an appropriate IAM role with ECS, VPC, and ALB permissions.

**Note**: Never commit AWS credentials to the repository. Always use environment variables, AWS CLI profiles, or IAM roles.

---

## Directory Structure

```
terraform/
├── providers.tf          # AWS provider configuration
├── main.tf              # VPC, ECS, ALB, networking, and IAM resources
├── variables.tf         # Input variable definitions with defaults
├── outputs.tf           # Output values (ALB DNS, cluster name, etc.)
├── terraform.tfvars     # Default values for non-sensitive variables
└── README.md            # This file
```

---

## Deployment Instructions

### 1. Prepare the Docker Image

Ensure the `simple-time-service` image is built and available. You have two options:

#### Option A: Push to Docker Hub

```bash
# Build the image (from the app root directory)
docker build -t simple-time-service:latest .

# Tag for Docker Hub
docker tag simple-time-service:latest <your-docker-hub-username>/simple-time-service:latest

# Push to Docker Hub
docker push <your-docker-hub-username>/simple-time-service:latest

# Update terraform.tfvars
# container_image = "<your-docker-hub-username>/simple-time-service"
```

#### Option B: Push to AWS ECR

```bash
# Create an ECR repository in your AWS account
aws ecr create-repository --repository-name simple-time-service --region us-east-1

# Retrieve login token
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Tag the image
docker tag simple-time-service:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/simple-time-service:latest

# Push to ECR
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/simple-time-service:latest

# Update terraform.tfvars
# container_image = "<account-id>.dkr.ecr.us-east-1.amazonaws.com/simple-time-service"
```

### 2. Configure Terraform Variables (Optional)

Edit `terraform.tfvars` to override defaults:

```hcl
aws_region             = "us-west-2"
project_name          = "my-time-service"
environment           = "prod"
container_image       = "<your-docker-hub-or-ecr-image-uri>"
desired_task_count    = 3
max_task_count        = 6
```

### 3. Initialize Terraform

```bash
cd terraform/
terraform init
```

This downloads the AWS provider and initializes the Terraform working directory.

### 4. Review the Plan

```bash
terraform plan
```

Review the resources that will be created. You should see:
- 1 VPC, 4 subnets, 1 NAT gateway, 1 Internet gateway
- 1 ECS cluster, 1 task definition, 1 ECS service
- 1 Application Load Balancer, 1 target group, 1 listener
- Security groups, IAM roles, CloudWatch logs
- Auto-scaling policies

### 5. Apply the Configuration

```bash
terraform apply
```

Review the plan once more, then type `yes` to confirm. Terraform will create all resources.

This typically takes **5-10 minutes**.

### 6. Retrieve the ALB DNS Name

After successful apply, Terraform will output the ALB DNS name:

```
Outputs:

alb_dns_name = "simple-time-service-alb-1234567890.us-east-1.elb.amazonaws.com"
alb_url = "http://simple-time-service-alb-1234567890.us-east-1.elb.amazonaws.com"
```

Copy the `alb_url` value.

---

## Accessing the Application

Once the infrastructure is deployed, access the Simple Time Service via the ALB:

### Using curl

```bash
# Get the current time and your IP
curl http://<alb-dns-name>/

# Expected response:
# {"timestamp":"2025-12-10T15:30:45.123456Z","ip":"203.0.113.5"}

# Health check
curl http://<alb-dns-name>/health

# Expected response:
# {"status":"healthy","timestamp":"2025-12-10T15:30:45.123456Z","service":"SimpleTimeService"}
```

### Using a web browser

Open `http://<alb-dns-name>/` in your browser.

---

## Monitoring and Troubleshooting

### View ECS Task Logs

```bash
# Using AWS CLI
aws logs tail /ecs/simple-time-service --follow

# Or navigate to CloudWatch Logs in the AWS Console
# Log Group: /ecs/simple-time-service
```

### Check ECS Service Status

```bash
# List tasks
aws ecs list-tasks --cluster simple-time-service-cluster --region us-east-1

# Describe a specific task
aws ecs describe-tasks \
  --cluster simple-time-service-cluster \
  --tasks <task-arn> \
  --region us-east-1
```

### Verify ALB Health

```bash
# Check target group health
aws elbv2 describe-target-health \
  --target-group-arn <target-group-arn> \
  --region us-east-1
```

### Common Issues

1. **Tasks stuck in PENDING**: Check NAT gateway routing; ensure tasks can reach the internet to pull the image.
2. **ALB returns 502**: Verify ECS tasks are healthy (check security group ingress rules, health check path).
3. **Image pull fails**: Ensure the Docker image is available in Docker Hub / ECR and the image URI in `terraform.tfvars` is correct.

---

## Customization

### Change AWS Region

```bash
# Option 1: Via environment variable
export AWS_REGION=us-west-2
terraform apply

# Option 2: Via terraform.tfvars
# aws_region = "us-west-2"
```

### Scale the Service

```bash
# Increase desired task count
terraform apply -var="desired_task_count=5" -var="max_task_count=10"
```

### Update Container Image

```bash
# Update terraform.tfvars or use command-line variable
terraform apply -var="container_image_tag=v1.0.0"
```

### Add Environment Variables

Edit `main.tf` in the `aws_ecs_task_definition` resource and add to the `environment` list:

```hcl
environment = [
  {
    name  = "ENABLE_PROXY_FIX"
    value = "1"
  },
  {
    name  = "CUSTOM_VAR"
    value = "custom-value"
  }
]
```

---

## Cleanup and Cost Management

To destroy all resources (stop incurring charges):

```bash
terraform destroy
```

Review the resources that will be deleted, then type `yes` to confirm.

**Cost Estimate**: With default settings (2 Fargate tasks, t3.micro equivalent, 1 NAT gateway):
- ECS Fargate: ~$15–30/month (depends on task count and runtime)
- NAT Gateway: ~$45/month
- ALB: ~$16/month
- **Total**: ~$76–91/month (can be higher with more tasks or longer runtime)

To reduce costs during development, reduce `desired_task_count` to 1 or destroy when not in use.

---

## Terraform State Management

By default, Terraform state is stored locally in `terraform/terraform.tfstate`. For production:

1. **Use a Remote State Backend** (e.g., S3 + DynamoDB):

```hcl
# Add to providers.tf
terraform {
  backend "s3" {
    bucket         = "my-terraform-state"
    key            = "simple-time-service/terraform.tfstate"
    region         = "us-east-1"
    dynamodb_table = "terraform-locks"
  }
}
```

2. **Enable State Locking**: Prevents concurrent modifications.

3. **Do Not Commit State**: Add `terraform.tfstate*` to `.gitignore`.

---

## Variable Reference

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `aws_region` | string | `us-east-1` | AWS region for deployment |
| `project_name` | string | `simple-time-service` | Project name (used in resource names) |
| `environment` | string | `dev` | Environment (dev/staging/prod) |
| `vpc_cidr` | string | `10.0.0.0/16` | VPC CIDR block |
| `public_subnet_1_cidr` | string | `10.0.1.0/24` | Public subnet 1 CIDR |
| `public_subnet_2_cidr` | string | `10.0.2.0/24` | Public subnet 2 CIDR |
| `private_subnet_1_cidr` | string | `10.0.10.0/24` | Private subnet 1 CIDR |
| `private_subnet_2_cidr` | string | `10.0.11.0/24` | Private subnet 2 CIDR |
| `container_image` | string | `simple-time-service` | Docker image URI |
| `container_image_tag` | string | `latest` | Docker image tag |
| `container_port` | number | `8000` | Container port |
| `task_cpu` | number | `256` | Fargate task CPU (256, 512, 1024, 2048, 4096) |
| `task_memory` | number | `512` | Fargate task memory (MB) |
| `desired_task_count` | number | `2` | Desired number of tasks |
| `max_task_count` | number | `4` | Max tasks for auto-scaling |

---

## Additional Resources

- [Terraform AWS Provider Documentation](https://registry.terraform.io/providers/hashicorp/aws/latest)
- [AWS ECS Fargate Best Practices](https://docs.aws.amazon.com/AmazonECS/latest/developerguide/getting-started-fargate.html)
- [AWS VPC Best Practices](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-best-practices.html)
- [Terraform Best Practices](https://www.terraform.io/docs/cloud/guides/recommended-practices.html)

---

## Support

For issues or questions:

1. Check the **Troubleshooting** section above.
2. Review CloudWatch Logs in the AWS Console.
3. Run `terraform destroy` to clean up and try again.
4. Consult the Terraform and AWS documentation.

---

**Last Updated**: December 2025
