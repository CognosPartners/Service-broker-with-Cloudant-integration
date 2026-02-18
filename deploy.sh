#!/bin/bash
#
# Example deployment script for IBM Code Engine
# Usage: ./deploy.sh <project-name> <image-registry>
#

set -e

PROJECT_NAME=${1:-service-broker}
REGISTRY=${2:-us.icr.io/my-registry}
IMAGE_NAME="$REGISTRY/$PROJECT_NAME"
TAG="latest"
FULL_IMAGE="$IMAGE_NAME:$TAG"

echo "=========================================="
echo "Service Broker Deployment to Code Engine"
echo "=========================================="
echo ""

# Validate inputs
if [ -z "$REGISTRY" ]; then
    echo "Error: Registry URL required"
    echo "Usage: ./deploy.sh <project-name> <image-registry>"
    exit 1
fi

# Build Docker image
echo "1. Building Docker image..."
docker build -t $FULL_IMAGE .

if [ $? -ne 0 ]; then
    echo "Error: Docker build failed"
    exit 1
fi

echo "   ✓ Image built: $FULL_IMAGE"
echo ""

# Push to registry
echo "2. Pushing image to registry..."
docker push $FULL_IMAGE

if [ $? -ne 0 ]; then
    echo "Error: Docker push failed"
    exit 1
fi

echo "   ✓ Image pushed: $FULL_IMAGE"
echo ""

# Create Code Engine project (if needed)
echo "3. Preparing Code Engine deployment..."

if ! ibmcloud ce project get --name $PROJECT_NAME &>/dev/null; then
    echo "   Creating new Code Engine project: $PROJECT_NAME"
    ibmcloud ce project create --name $PROJECT_NAME
fi

echo "   ✓ Project ready: $PROJECT_NAME"
echo ""

# Select project
ibmcloud ce project select -n $PROJECT_NAME

# Deploy application
echo "4. Deploying application to Code Engine..."

ibmcloud ce app create \
    --name service-broker \
    --image $FULL_IMAGE \
    --port 8080 \
    --min-scale 1 \
    --max-scale 10 \
    --cpu 0.5 \
    --memory 512M \
    --env BROKER_USERNAME=broker_user \
    --env BROKER_PASSWORD=broker_password \
    --env SERVICE_ID=service-guid-here \
    --env SERVICE_NAME=example-service \
    --env PLAN_ID=plan-guid-here \
    --env PLAN_NAME=standard \
    --env FLASK_ENV=production \
    --wait

if [ $? -ne 0 ]; then
    echo "Error: Application creation failed"
    exit 1
fi

echo "   ✓ Application deployed"
echo ""

# Get application URL
echo "5. Getting application details..."
APP_URL=$(ibmcloud ce app get --name service-broker --output url)

echo ""
echo "=========================================="
echo "✓ Deployment Successful!"
echo "=========================================="
echo ""
echo "Application URL: $APP_URL"
echo ""
echo "Register this broker with IBM Cloud:"
echo "  Broker URL: $APP_URL"
echo "  Username: broker_user"
echo "  Password: broker_password"
echo ""
echo "Test the broker:"
echo "  curl -u broker_user:broker_password \\"
echo "    -H 'X-Broker-Api-Version: 2.12' \\"
echo "    $APP_URL/v2/catalog"
echo ""
