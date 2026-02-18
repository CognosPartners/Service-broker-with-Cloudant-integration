# IBM Code Engine Deployment Guide

This guide walks you through deploying the Service Broker to **IBM Cloud Code Engine**.

---

## **Prerequisites**

1. **IBM Cloud Account** with Code Engine enabled
2. **IBM Cloud CLI** installed (`ibmcloud` command)
3. **Docker Hub or IBM Container Registry** account (for pushing the image)
4. **Service Broker Docker image** built locally: `my-service-broker:latest`
5. **IBM Cloudant** instance provisioned (for persistent storage)

---

## **Step 1: Authenticate with IBM Cloud**

```bash
ibmcloud login --sso
ibmcloud target -r <region>  # e.g., us-south
```

---

## **Step 2: Create a Code Engine Project**

```bash
ibmcloud ce project create --name service-broker-project
ibmcloud ce project select --name service-broker-project
```

---

## **Step 3: Push Docker Image to Registry**

### Option A: Docker Hub

```bash
# Tag image
docker tag my-service-broker:latest <your-dockerhub-username>/my-service-broker:latest

# Login to Docker Hub
docker login

# Push image
docker push <your-dockerhub-username>/my-service-broker:latest
```

### Option B: IBM Container Registry (ICR)

```bash
# Login to ICR
ibmcloud cr login --skip-va

# Tag image
docker tag my-service-broker:latest icr.io/<namespace>/my-service-broker:latest

# Push image
docker push icr.io/<namespace>/my-service-broker:latest
```

---

## **Step 4: Create IBM Cloud Secret for Cloudant Credentials**

Create a JSON secret with your Cloudant credentials:

```bash
ibmcloud ce secret create \
  --name cloudant-secret \
  --from-literal CLOUDANT_URL="https://<account>.cloudantnosqldb.appdomain.cloud" \
  --from-literal CLOUDANT_API_KEY="<your-api-key>" \
  --from-literal CLOUDANT_DB_NAME="service-broker"
```

Create a secret for broker credentials:

```bash
ibmcloud ce secret create \
  --name broker-secret \
  --from-literal BROKER_USERNAME="<username>" \
  --from-literal BROKER_PASSWORD="<password>"
```

---

## **Step 5: Create Environment Variables**

Create a config map for environment variables:

```bash
ibmcloud ce configmap create \
  --name broker-config \
  --from-literal SERVICE_ID="my-service" \
  --from-literal PLAN_ID="standard-plan" \
  --from-literal USE_CLOUDANT="true"
```

---

## **Step 6: Deploy Application to Code Engine**

### Deploy as an Application (recommended for service broker)

```bash
ibmcloud ce app create \
  --name service-broker \
  --image <your-registry>/my-service-broker:latest \
  --port 8080 \
  --memory 512M \
  --cpu 0.5 \
  --env-from-secret cloudant-secret \
  --env-from-secret broker-secret \
  --env-from-configmap broker-config \
  --min-scale 1 \
  --max-scale 3 \
  --request-timeout 300
```

### Wait for deployment to complete

```bash
ibmcloud ce app get --name service-broker
```

Look for `Status: Ready` and note the public URL.

---

## **Step 7: Verify Deployment**

### Get the application URL

```bash
ibmcloud ce app get --name service-broker --output url
```

Example output:
```
https://service-broker.c.us-south.codeengine.cloud
```

### Test the health endpoint

```bash
curl https://service-broker.c.us-south.codeengine.cloud/health
```

Expected output:
```json
{"status": "healthy"}
```

### Test the catalog endpoint

```bash
curl -X GET https://service-broker.c.us-south.codeengine.cloud/v2/catalog \
  -H "X-Broker-Api-Version: 2.12" \
  -H "Authorization: Basic $(echo -n 'username:password' | base64)"
```

---

## **Step 8: Register Service Broker with Cloud Foundry (Optional)**

If you're using Cloud Foundry with the Service Broker, register it:

```bash
cf create-service-broker <broker-name> <username> <password> https://service-broker.c.us-south.codeengine.cloud --space-scoped
```

---

## **Step 9: Monitor Logs**

View application logs:

```bash
ibmcloud ce app logs --name service-broker
```

Follow logs in real-time:

```bash
ibmcloud ce app logs --name service-broker --follow
```

---

## **Step 10: Update Application**

If you make code changes and rebuild the image:

```bash
# Rebuild image
docker build -t my-service-broker:latest .

# Push to registry
docker push <your-registry>/my-service-broker:latest

# Redeploy (Code Engine will pull the latest image)
ibmcloud ce app update --name service-broker --image <your-registry>/my-service-broker:latest
```

---

## **Environment Variables Summary**

| Variable | Required | Example |
|----------|----------|---------|
| `USE_CLOUDANT` | No | `true` |
| `CLOUDANT_URL` | Yes (if USE_CLOUDANT=true) | `https://account.cloudantnosqldb.appdomain.cloud` |
| `CLOUDANT_API_KEY` | Yes (if USE_CLOUDANT=true) | `<api-key>` |
| `CLOUDANT_DB_NAME` | No | `service-broker` |
| `BROKER_USERNAME` | No | `username` |
| `BROKER_PASSWORD` | No | `password` |
| `SERVICE_ID` | No | `my-service` |
| `PLAN_ID` | No | `standard-plan` |
| `PORT` | No | `8080` |

---

## **Troubleshooting**

### Application fails to start
- Check logs: `ibmcloud ce app logs --name service-broker`
- Verify Cloudant credentials are correct
- Check image is accessible from your registry

### 500 errors in API calls
- Verify Cloudant connectivity: ensure credentials and URL are correct
- Check broker credentials in request headers

### Image pull errors
- Verify registry credentials: `ibmcloud cr login`
- Check image name and tag are correct
- Ensure image is public or use proper authentication

### High latency or timeouts
- Increase memory: `ibmcloud ce app update --name service-broker --memory 1G`
- Increase scale: `ibmcloud ce app update --name service-broker --max-scale 5`

---

## **API Endpoints**

Once deployed, the following endpoints are available:

### Public Endpoints (no auth)
- `GET /health` — Health check
- `GET /ready` — Readiness check
- `GET /instances/<instance_id>` — Get instance details with unique ID

### OSB API Endpoints (require auth)
- `GET /v2/catalog` — Get service catalog
- `PUT /v2/service_instances/<instance_id>` — Provision instance
- `PATCH /v2/service_instances/<instance_id>` — Update instance
- `DELETE /v2/service_instances/<instance_id>` — Deprovision instance
- `GET /v2/service_instances/<instance_id>/last_operation` — Get operation status
- `PUT /v2/service_instances/<instance_id>/service_bindings/<binding_id>` — Create binding
- `DELETE /v2/service_instances/<instance_id>/service_bindings/<binding_id>` — Delete binding

---

## **Next Steps**

1. Test all endpoints against the deployed broker
2. Monitor Cloudant database for instance/binding documents
3. Set up monitoring and alerting (optional)
4. Configure auto-scaling policies if needed

---

**Questions?** Check [README.md](README.md) or [CLOUDANT_SETUP.md](CLOUDANT_SETUP.md).
