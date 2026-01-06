# AWS Deployment Guide for Science Bowl Quiz

This guide covers multiple options for deploying the Science Bowl Quiz application to AWS.

## Prerequisites

- AWS Account with appropriate permissions
- AWS CLI installed and configured
- Docker installed locally (for building images)
- Basic knowledge of AWS services

## Option 1: AWS ECS with Fargate (Recommended)

ECS Fargate is a serverless container platform that manages infrastructure for you.

### Step 1: Create ECR Repository

1. **Create ECR repositories for backend and frontend:**
   ```bash
   aws ecr create-repository --repository-name scibow-backend --region us-east-1
   aws ecr create-repository --repository-name scibow-frontend --region us-east-1
   ```

2. **Get login token and authenticate:**
   ```bash
   aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com
   ```

### Step 2: Build and Push Docker Images

1. **Build backend image:**
   ```bash
   docker build -t scibow-backend -f backend/Dockerfile .
   docker tag scibow-backend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/scibow-backend:latest
   docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/scibow-backend:latest
   ```

2. **Build frontend image:**
   ```bash
   docker build -t scibow-frontend -f frontend/Dockerfile .
   docker tag scibow-frontend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/scibow-frontend:latest
   docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/scibow-frontend:latest
   ```

### Step 3: Set Up MongoDB

**Option A: Use MongoDB Atlas (Recommended)**
1. Sign up at https://www.mongodb.com/cloud/atlas
2. Create a free cluster
3. Get connection string
4. Update environment variables with Atlas connection string

**Option B: Deploy MongoDB on EC2**
1. Launch EC2 instance (t3.medium or larger)
2. Install Docker on EC2
3. Run MongoDB container:
   ```bash
   docker run -d -p 27017:27017 --name mongodb \
     -v mongodb_data:/data/db \
     -e MONGO_INITDB_DATABASE=scibow \
     mongo:7
   ```

### Step 4: Create ECS Cluster

1. **Create cluster via AWS Console:**
   - Go to ECS → Clusters → Create Cluster
   - Choose "Fargate" infrastructure
   - Name: `scibow-cluster`

2. **Or via CLI:**
   ```bash
   aws ecs create-cluster --cluster-name scibow-cluster --region us-east-1
   ```

### Step 5: Create Task Definitions

Create `ecs-task-definition-backend.json`:
```json
{
  "family": "scibow-backend",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "containerDefinitions": [
    {
      "name": "backend",
      "image": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/scibow-backend:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "DB_HOST",
          "value": "<mongodb-host>"
        },
        {
          "name": "DB_PORT",
          "value": "27017"
        },
        {
          "name": "DB_NAME",
          "value": "scibow"
        },
        {
          "name": "CORS_ORIGINS",
          "value": "https://<your-domain>"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/scibow-backend",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

Create `ecs-task-definition-frontend.json`:
```json
{
  "family": "scibow-frontend",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "256",
  "memory": "512",
  "containerDefinitions": [
    {
      "name": "frontend",
      "image": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/scibow-frontend:latest",
      "portMappings": [
        {
          "containerPort": 80,
          "protocol": "tcp"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/scibow-frontend",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

### Step 6: Create CloudWatch Log Groups

```bash
aws logs create-log-group --log-group-name /ecs/scibow-backend --region us-east-1
aws logs create-log-group --log-group-name /ecs/scibow-frontend --region us-east-1
```

### Step 7: Register Task Definitions

```bash
aws ecs register-task-definition --cli-input-json file://ecs-task-definition-backend.json
aws ecs register-task-definition --cli-input-json file://ecs-task-definition-frontend.json
```

### Step 8: Create Application Load Balancer

1. **Create ALB via Console:**
   - Go to EC2 → Load Balancers → Create Load Balancer
   - Choose Application Load Balancer
   - Configure listeners (HTTP:80, HTTPS:443)
   - Create target groups for backend (port 8000) and frontend (port 80)

2. **Create security group:**
   - Allow inbound: HTTP (80), HTTPS (443), Backend API (8000)
   - Allow outbound: All traffic

### Step 9: Create ECS Services

```bash
aws ecs create-service \
  --cluster scibow-cluster \
  --service-name scibow-backend \
  --task-definition scibow-backend \
  --desired-count 1 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=ENABLED}" \
  --load-balancers "targetGroupArn=arn:aws:elasticloadbalancing:us-east-1:xxx:targetgroup/backend-tg/xxx,containerName=backend,containerPort=8000"

aws ecs create-service \
  --cluster scibow-cluster \
  --service-name scibow-frontend \
  --task-definition scibow-frontend \
  --desired-count 1 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-xxx],securityGroups=[sg-xxx],assignPublicIp=ENABLED}" \
  --load-balancers "targetGroupArn=arn:aws:elasticloadbalancing:us-east-1:xxx:targetgroup/frontend-tg/xxx,containerName=frontend,containerPort=80"
```

### Step 10: Configure ALB Rules

- Route `/api/*` to backend target group
- Route `/*` to frontend target group

---

## Option 2: EC2 with Docker Compose (Simplest)

### Step 1: Launch EC2 Instance

1. **Launch instance:**
   - AMI: Amazon Linux 2023 or Ubuntu 22.04
   - Instance type: t3.medium or larger
   - Security group: Allow SSH (22), HTTP (80), HTTPS (443), Backend (8000)
   - Storage: 20GB minimum

2. **Connect to instance:**
   ```bash
   ssh -i your-key.pem ec2-user@<instance-ip>
   ```

### Step 2: Install Docker and Docker Compose

**For Amazon Linux:**
```bash
sudo yum update -y
sudo yum install docker -y
sudo systemctl start docker
sudo systemctl enable docker
sudo usermod -a -G docker ec2-user

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

**For Ubuntu:**
```bash
sudo apt-get update
sudo apt-get install docker.io docker-compose-plugin -y
sudo systemctl start docker
sudo systemctl enable docker
sudo usermod -aG docker ubuntu
```

### Step 3: Clone and Deploy Application

```bash
# Install Git
sudo yum install git -y  # Amazon Linux
# or
sudo apt-get install git -y  # Ubuntu

# Clone repository
git clone <your-repo-url>
cd scibow

# Make startup script executable
chmod +x docker-start.sh

# Start application
./docker-start.sh
```

### Step 4: Set Up Domain and SSL (Optional)

1. **Point domain to EC2 IP:**
   - Create A record in Route 53 or your DNS provider

2. **Install Certbot for SSL:**
   ```bash
   sudo yum install certbot -y
   sudo certbot certonly --standalone -d yourdomain.com
   ```

3. **Configure Nginx reverse proxy:**
   ```bash
   sudo yum install nginx -y
   # Configure nginx to proxy to Docker containers
   ```

### Step 5: Set Up Auto-restart

Create systemd service `/etc/systemd/system/scibow.service`:
```ini
[Unit]
Description=Science Bowl Quiz Application
Requires=docker.service
After=docker.service

[Service]
Type=oneshot
RemainAfterExit=yes
WorkingDirectory=/home/ec2-user/scibow
ExecStart=/usr/local/bin/docker-compose up -d
ExecStop=/usr/local/bin/docker-compose down
User=ec2-user

[Install]
WantedBy=multi-user.target
```

Enable service:
```bash
sudo systemctl enable scibow
sudo systemctl start scibow
```

---

## Option 3: AWS App Runner (Easiest for Serverless)

### Step 1: Push Images to ECR

Follow Step 1 and Step 2 from Option 1.

### Step 2: Create App Runner Service

1. **Via Console:**
   - Go to App Runner → Create service
   - Source: Container registry (ECR)
   - Select backend image
   - Configure: Port 8000, Environment variables
   - Create service

2. **Repeat for frontend:**
   - Create another App Runner service for frontend
   - Port 80

### Step 3: Configure Custom Domain

- Add custom domain in App Runner console
- App Runner provides SSL automatically

---

## Option 4: AWS Elastic Beanstalk (Docker Platform)

### Step 1: Create Dockerrun.aws.json

Create `Dockerrun.aws.json`:
```json
{
  "AWSEBDockerrunVersion": 2,
  "containerDefinitions": [
    {
      "name": "backend",
      "image": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/scibow-backend:latest",
      "essential": true,
      "memory": 1024,
      "portMappings": [
        {
          "hostPort": 8000,
          "containerPort": 8000
        }
      ],
      "environment": [
        {
          "name": "DB_HOST",
          "value": "<mongodb-host>"
        }
      ]
    },
    {
      "name": "frontend",
      "image": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/scibow-frontend:latest",
      "essential": true,
      "memory": 512,
      "portMappings": [
        {
          "hostPort": 80,
          "containerPort": 80
        }
      ],
      "links": ["backend"]
    }
  ]
}
```

### Step 2: Deploy via EB CLI

```bash
# Install EB CLI
pip install awsebcli

# Initialize
eb init -p docker scibow-app

# Create environment
eb create scibow-env

# Deploy
eb deploy
```

---

## Environment Variables Configuration

### MongoDB Connection

**For MongoDB Atlas:**
```
DB_HOST=<cluster>.mongodb.net
DB_PORT=27017
DB_NAME=scibow
DB_USER=<username>
DB_PASSWORD=<password>
```

**For EC2 MongoDB:**
```
DB_HOST=<ec2-private-ip>
DB_PORT=27017
DB_NAME=scibow
```

### CORS Configuration

```
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
```

### Security

- Use AWS Secrets Manager for sensitive data
- Use IAM roles for ECS tasks
- Enable VPC for network isolation
- Use Security Groups to restrict access

---

## Cost Optimization Tips

1. **Use Reserved Instances** for EC2 (if using EC2 option)
2. **Use Spot Instances** for non-production
3. **Enable Auto Scaling** to scale down during low usage
4. **Use CloudFront** for frontend CDN caching
5. **Use S3** for static assets
6. **MongoDB Atlas** free tier for development

---

## Monitoring and Logging

1. **CloudWatch Logs:**
   - Container logs automatically sent to CloudWatch
   - Set up log retention policies

2. **CloudWatch Metrics:**
   - Monitor CPU, memory, network
   - Set up alarms for thresholds

3. **Application Insights:**
   - Enable X-Ray for distributed tracing
   - Monitor API response times

---

## Backup and Disaster Recovery

1. **MongoDB Backups:**
   - Enable automated backups in MongoDB Atlas
   - Or use AWS Backup for EC2-hosted MongoDB

2. **Application State:**
   - Store Docker images in ECR
   - Version control all configuration

3. **Database Snapshots:**
   - Regular EBS snapshots for EC2 MongoDB
   - Automated snapshots in MongoDB Atlas

---

## Security Best Practices

1. **Network Security:**
   - Use VPC with private subnets
   - Security groups with least privilege
   - Use ALB/NLB instead of exposing containers directly

2. **Authentication:**
   - Use IAM roles instead of access keys
   - Enable MFA for AWS console
   - Rotate credentials regularly

3. **Data Encryption:**
   - Encrypt data at rest (EBS, RDS)
   - Use TLS/SSL for data in transit
   - Enable encryption in MongoDB

4. **Secrets Management:**
   - Use AWS Secrets Manager
   - Never commit secrets to Git
   - Use environment variables securely

---

## Troubleshooting

### Common Issues

1. **Containers not starting:**
   - Check CloudWatch logs
   - Verify security group rules
   - Check task definition configuration

2. **Database connection issues:**
   - Verify security group allows MongoDB port
   - Check VPC routing
   - Verify connection string format

3. **High costs:**
   - Review CloudWatch metrics
   - Check for idle resources
   - Use cost explorer to identify spending

---

## Quick Start Script

Save as `deploy-to-aws.sh`:

```bash
#!/bin/bash
set -e

REGION="us-east-1"
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
ECR_BASE="${ACCOUNT_ID}.dkr.ecr.${REGION}.amazonaws.com"

echo "Building and pushing images..."

# Backend
docker build -t scibow-backend -f backend/Dockerfile .
docker tag scibow-backend:latest ${ECR_BASE}/scibow-backend:latest
docker push ${ECR_BASE}/scibow-backend:latest

# Frontend
docker build -t scibow-frontend -f frontend/Dockerfile .
docker tag scibow-frontend:latest ${ECR_BASE}/scibow-frontend:latest
docker push ${ECR_BASE}/scibow-frontend:latest

echo "Images pushed to ECR"
echo "Next steps:"
echo "1. Create ECS cluster and services"
echo "2. Configure load balancer"
echo "3. Set up MongoDB (Atlas or EC2)"
```

---

## Recommended Architecture

For production, recommended setup:

```
Internet
  ↓
CloudFront (CDN)
  ↓
Application Load Balancer
  ↓
┌─────────────────┬─────────────────┐
│  ECS Fargate    │   ECS Fargate   │
│   (Frontend)    │    (Backend)    │
└─────────────────┴─────────────────┘
                      ↓
              MongoDB Atlas
              (or EC2 MongoDB)
```

This provides:
- High availability
- Auto-scaling
- SSL termination
- CDN caching
- Managed infrastructure

---

For detailed AWS service documentation, refer to:
- [ECS Documentation](https://docs.aws.amazon.com/ecs/)
- [ECR Documentation](https://docs.aws.amazon.com/ecr/)
- [App Runner Documentation](https://docs.aws.amazon.com/apprunner/)

