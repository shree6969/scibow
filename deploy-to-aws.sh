#!/bin/bash

set -e

REGION="${AWS_REGION:-us-east-1}"
ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text 2>/dev/null || echo "")

if [ -z "$ACCOUNT_ID" ]; then
    echo "❌ Error: AWS CLI not configured or not authenticated"
    echo "Please run: aws configure"
    exit 1
fi

ECR_BASE="${ACCOUNT_ID}.dkr.ecr.${REGION}.amazonaws.com"

echo "=========================================="
echo "  AWS Deployment Helper"
echo "=========================================="
echo ""
echo "Region: $REGION"
echo "Account ID: $ACCOUNT_ID"
echo "ECR Base: $ECR_BASE"
echo ""

# Check if ECR repositories exist, create if not
echo "Checking ECR repositories..."
if ! aws ecr describe-repositories --repository-names scibow-backend --region $REGION &>/dev/null; then
    echo "Creating scibow-backend repository..."
    aws ecr create-repository --repository-name scibow-backend --region $REGION
fi

if ! aws ecr describe-repositories --repository-names scibow-frontend --region $REGION &>/dev/null; then
    echo "Creating scibow-frontend repository..."
    aws ecr create-repository --repository-name scibow-frontend --region $REGION
fi

# Login to ECR
echo ""
echo "Logging in to ECR..."
aws ecr get-login-password --region $REGION | docker login --username AWS --password-stdin $ECR_BASE

# Build and push backend
echo ""
echo "Building backend image..."
docker build -t scibow-backend -f backend/Dockerfile .

echo "Tagging backend image..."
docker tag scibow-backend:latest ${ECR_BASE}/scibow-backend:latest

echo "Pushing backend image to ECR..."
docker push ${ECR_BASE}/scibow-backend:latest

# Build and push frontend
echo ""
echo "Building frontend image..."
docker build -t scibow-frontend -f frontend/Dockerfile .

echo "Tagging frontend image..."
docker tag scibow-frontend:latest ${ECR_BASE}/scibow-frontend:latest

echo "Pushing frontend image to ECR..."
docker push ${ECR_BASE}/scibow-frontend:latest

echo ""
echo "=========================================="
echo "  ✅ Images pushed successfully!"
echo "=========================================="
echo ""
echo "Backend image: ${ECR_BASE}/scibow-backend:latest"
echo "Frontend image: ${ECR_BASE}/scibow-frontend:latest"
echo ""
echo "Next steps:"
echo "1. Set up MongoDB (MongoDB Atlas or EC2)"
echo "2. Create ECS cluster and services (see AWS_DEPLOYMENT.md)"
echo "3. Configure Application Load Balancer"
echo "4. Set up domain and SSL certificate"
echo ""
echo "For detailed instructions, see AWS_DEPLOYMENT.md"

