# Default values for non-sensitive Terraform variables
# Feel free to override these values via command line (-var) or environment variables (TF_VAR_*)

# AWS Configuration
aws_region  = "us-east-1"
project_name = "simple-time-service"
environment = "dev"

# VPC and Networking
vpc_cidr              = "10.0.0.0/16"
public_subnet_1_cidr  = "10.0.1.0/24"
public_subnet_2_cidr  = "10.0.2.0/24"
private_subnet_1_cidr = "10.0.10.0/24"
private_subnet_2_cidr = "10.0.11.0/24"

# Container Configuration
container_name      = "simple-time-service"
container_port      = 8000
container_image     = "docker.io/asifkhanbk/simpe-time-service"
container_image_tag = "latest"

# ECS Task Configuration
task_cpu            = 256
task_memory         = 512
desired_task_count  = 2
max_task_count      = 4
