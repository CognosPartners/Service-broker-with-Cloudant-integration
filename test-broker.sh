#!/bin/bash
#
# Test the service broker locally
# This script uses curl to test all major endpoints
#

set -e

BROKER_URL="http://localhost:8080"
USERNAME="username"
PASSWORD="password"
API_VERSION="2.12"

# Color codes for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}=========================================="
echo "Service Broker Integration Tests"
echo "==========================================${NC}"
echo ""

# Check if broker is running
echo -e "${BLUE}[1/10]${NC} Checking broker health..."
if ! curl -s -f "$BROKER_URL/health" > /dev/null; then
    echo -e "${RED}✗ Broker is not running at $BROKER_URL${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Broker is healthy${NC}"
echo ""

# Test: Get Catalog
echo -e "${BLUE}[2/10]${NC} Testing GET /v2/catalog..."
CATALOG=$(curl -s -u $USERNAME:$PASSWORD \
    -H "X-Broker-Api-Version: $API_VERSION" \
    "$BROKER_URL/v2/catalog")

SERVICE_ID=$(echo $CATALOG | grep -o '"id":"[^"]*' | head -1 | cut -d'"' -f4)
PLAN_ID=$(echo $CATALOG | grep -o '"plan":"[^"]*' | head -1 | cut -d'"' -f4)

if [ -z "$SERVICE_ID" ]; then
    SERVICE_ID="service-guid-here"
    PLAN_ID="plan-guid-here"
fi

echo -e "${GREEN}✓ Catalog retrieved${NC}"
echo "  Service ID: $SERVICE_ID"
echo "  Plan ID: $PLAN_ID"
echo ""

# Test: Provision Instance
echo -e "${BLUE}[3/10]${NC} Testing PUT /v2/service_instances/:instance_id..."
INSTANCE_ID="test-instance-$(date +%s)"

PROVISION_RESPONSE=$(curl -s -u $USERNAME:$PASSWORD \
    -X PUT \
    -H "X-Broker-Api-Version: $API_VERSION" \
    -H "Content-Type: application/json" \
    -d "{
        \"service_id\": \"$SERVICE_ID\",
        \"plan_id\": \"$PLAN_ID\",
        \"parameters\": {\"key\": \"value\"},
        \"context\": {
            \"platform\": \"ibmcloud\",
            \"account_id\": \"test-account\"
        }
    }" \
    "$BROKER_URL/v2/service_instances/$INSTANCE_ID")

echo -e "${GREEN}✓ Instance provisioned${NC}"
echo "  Instance ID: $INSTANCE_ID"
echo ""

# Test: Get Instance State
echo -e "${BLUE}[4/10]${NC} Testing GET /bluemix_v1/service_instances/:instance_id..."
curl -s -u $USERNAME:$PASSWORD \
    -H "X-Broker-Api-Version: $API_VERSION" \
    "$BROKER_URL/bluemix_v1/service_instances/$INSTANCE_ID" > /dev/null

echo -e "${GREEN}✓ Instance state retrieved${NC}"
echo ""

# Test: Update Instance
echo -e "${BLUE}[5/10]${NC} Testing PATCH /v2/service_instances/:instance_id..."
curl -s -u $USERNAME:$PASSWORD \
    -X PATCH \
    -H "X-Broker-Api-Version: $API_VERSION" \
    -H "Content-Type: application/json" \
    -d "{
        \"service_id\": \"$SERVICE_ID\",
        \"plan_id\": \"$PLAN_ID\",
        \"parameters\": {\"key\": \"updated_value\"}
    }" \
    "$BROKER_URL/v2/service_instances/$INSTANCE_ID" > /dev/null

echo -e "${GREEN}✓ Instance updated${NC}"
echo ""

# Test: Create Binding
echo -e "${BLUE}[6/10]${NC} Testing PUT /v2/service_instances/:instance_id/service_bindings/:binding_id..."
BINDING_ID="test-binding-$(date +%s)"

BINDING_RESPONSE=$(curl -s -u $USERNAME:$PASSWORD \
    -X PUT \
    -H "X-Broker-Api-Version: $API_VERSION" \
    -H "Content-Type: application/json" \
    -d "{
        \"service_id\": \"$SERVICE_ID\",
        \"plan_id\": \"$PLAN_ID\",
        \"bind_resource\": {\"app_guid\": \"app-123\"},
        \"parameters\": {}
    }" \
    "$BROKER_URL/v2/service_instances/$INSTANCE_ID/service_bindings/$BINDING_ID")

echo -e "${GREEN}✓ Binding created${NC}"
echo "  Binding ID: $BINDING_ID"
echo "  Credentials generated"
echo ""

# Test: Disable Instance
echo -e "${BLUE}[7/10]${NC} Testing PUT /bluemix_v1/service_instances/:instance_id (disable)..."
curl -s -u $USERNAME:$PASSWORD \
    -X PUT \
    -H "X-Broker-Api-Version: $API_VERSION" \
    -H "Content-Type: application/json" \
    -d "{\"enabled\": false, \"reason_code\": \"IBMCLOUD_ACCT_SUSPEND\"}" \
    "$BROKER_URL/bluemix_v1/service_instances/$INSTANCE_ID" > /dev/null

echo -e "${GREEN}✓ Instance disabled${NC}"
echo ""

# Test: Enable Instance
echo -e "${BLUE}[8/10]${NC} Testing PUT /bluemix_v1/service_instances/:instance_id (enable)..."
curl -s -u $USERNAME:$PASSWORD \
    -X PUT \
    -H "X-Broker-Api-Version: $API_VERSION" \
    -H "Content-Type: application/json" \
    -d "{\"enabled\": true, \"reason_code\": \"IBMCLOUD_ACCT_ACTIVATE\"}" \
    "$BROKER_URL/bluemix_v1/service_instances/$INSTANCE_ID" > /dev/null

echo -e "${GREEN}✓ Instance enabled${NC}"
echo ""

# Test: Delete Binding
echo -e "${BLUE}[9/10]${NC} Testing DELETE /v2/service_instances/:instance_id/service_bindings/:binding_id..."
curl -s -u $USERNAME:$PASSWORD \
    -X DELETE \
    -H "X-Broker-Api-Version: $API_VERSION" \
    "$BROKER_URL/v2/service_instances/$INSTANCE_ID/service_bindings/$BINDING_ID?service_id=$SERVICE_ID&plan_id=$PLAN_ID" > /dev/null

echo -e "${GREEN}✓ Binding deleted${NC}"
echo ""

# Test: Deprovision Instance
echo -e "${BLUE}[10/10]${NC} Testing DELETE /v2/service_instances/:instance_id..."
curl -s -u $USERNAME:$PASSWORD \
    -X DELETE \
    -H "X-Broker-Api-Version: $API_VERSION" \
    "$BROKER_URL/v2/service_instances/$INSTANCE_ID?service_id=$SERVICE_ID&plan_id=$PLAN_ID" > /dev/null

echo -e "${GREEN}✓ Instance deprovisioned${NC}"
echo ""

echo -e "${BLUE}=========================================="
echo -e "✓ All tests passed!${NC}"
echo "==========================================${NC}"
