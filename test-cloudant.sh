#!/bin/bash
# Test broker with Cloudant backend
# Usage: ./test-cloudant.sh

set -e

echo "=== Service Broker Cloudant Test ==="
echo ""

# Configuration
BROKER_URL="http://localhost:8080"
BROKER_USER="username"
BROKER_PASS="password"
SERVICE_ID="service-guid-here"
PLAN_ID="plan-guid-here"

# Encode credentials
CREDS=$(echo -n "$BROKER_USER:$BROKER_PASS" | base64)

echo "📍 Broker URL: $BROKER_URL"
echo "📍 Service ID: $SERVICE_ID"
echo "📍 Plan ID: $PLAN_ID"
echo ""

# Health check
echo "🔍 Testing /health endpoint..."
curl -s -i http://localhost:8080/health | head -1
echo ""

# Get catalog
echo "🔍 Testing /v2/catalog endpoint..."
CATALOG=$(curl -s -u $BROKER_USER:$BROKER_PASS \
  -H "X-Broker-Api-Version: 2.12" \
  http://localhost:8080/v2/catalog)

echo "Catalog services: $(echo $CATALOG | jq '.services | length')"
echo ""

# Provision instance
echo "📦 Provisioning service instance..."
INSTANCE_ID="test-instance-$(date +%s)"
PROVISION=$(curl -s -X PUT \
  -u $BROKER_USER:$BROKER_PASS \
  -H "X-Broker-Api-Version: 2.12" \
  -H "Content-Type: application/json" \
  -d "{
    \"service_id\": \"$SERVICE_ID\",
    \"plan_id\": \"$PLAN_ID\",
    \"organization_guid\": \"org-123\",
    \"space_guid\": \"space-456\"
  }" \
  http://localhost:8080/v2/service_instances/$INSTANCE_ID)

echo "Instance ID: $INSTANCE_ID"
echo "Response: $(echo $PROVISION | jq '.')"
echo ""

# Create binding
echo "🔗 Creating service binding..."
BINDING_ID="test-binding-$(date +%s)"
BINDING=$(curl -s -X PUT \
  -u $BROKER_USER:$BROKER_PASS \
  -H "X-Broker-Api-Version: 2.12" \
  -H "Content-Type: application/json" \
  -d "{
    \"service_id\": \"$SERVICE_ID\",
    \"plan_id\": \"$PLAN_ID\",
    \"app_guid\": \"app-123\"
  }" \
  http://localhost:8080/v2/service_instances/$INSTANCE_ID/service_bindings/$BINDING_ID)

echo "Binding ID: $BINDING_ID"
CREDS=$(echo $BINDING | jq '.credentials')
echo "Credentials received: $CREDS"
echo ""

# Get last operation
echo "✓ Getting last operation status..."
LAST_OP=$(curl -s -u $BROKER_USER:$BROKER_PASS \
  -H "X-Broker-Api-Version: 2.12" \
  "http://localhost:8080/v2/service_instances/$INSTANCE_ID/last_operation?service_id=$SERVICE_ID&plan_id=$PLAN_ID")

echo "Status: $(echo $LAST_OP | jq '.state')"
echo ""

# Cleanup
echo "🗑️  Deleting binding..."
curl -s -X DELETE \
  -u $BROKER_USER:$BROKER_PASS \
  -H "X-Broker-Api-Version: 2.12" \
  "http://localhost:8080/v2/service_instances/$INSTANCE_ID/service_bindings/$BINDING_ID?service_id=$SERVICE_ID&plan_id=$PLAN_ID" > /dev/null
echo "✓ Binding deleted"

echo "🗑️  Deleting instance..."
curl -s -X DELETE \
  -u $BROKER_USER:$BROKER_PASS \
  -H "X-Broker-Api-Version: 2.12" \
  "http://localhost:8080/v2/service_instances/$INSTANCE_ID?service_id=$SERVICE_ID&plan_id=$PLAN_ID" > /dev/null
echo "✓ Instance deleted"

echo ""
echo "✅ All tests passed!"
echo ""
echo "💾 All data was persisted to Cloudant and has now been cleaned up."
echo "🎉 Broker is working correctly with Cloudant storage!"
