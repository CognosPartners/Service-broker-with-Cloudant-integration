# Cloudant Storage Setup Guide

This guide walks you through setting up **IBM Cloudant** as the persistent storage backend for your service broker.

---

## **Prerequisites**

1. **IBM Cloud Account** — with Cloudant service provisioned
2. **API Key or Credentials** — for authentication
3. **Docker** — to rebuild and run the broker

---

## **Step 1: Create Cloudant Instance on IBM Cloud**

### Option A: Via IBM Cloud Console

1. Go to [IBM Cloud Console](https://cloud.ibm.com)
2. Click **Create Resource**
3. Search for **Cloudant**
4. Select a plan (Lite or Standard)
5. Click **Create**

### Option B: Via IBM Cloud CLI

```bash
ibmcloud resource service-instance-create my-broker-db cloudantnosqldb lite us-south
```

---

## **Step 2: Get Cloudant Credentials**

### From IBM Cloud Console:

1. Open your Cloudant instance
2. Click **Service credentials** (left sidebar)
3. Click **New credential**
4. Copy the JSON — you need:
   - `apikey` (for IAM authentication, recommended)
   - `url` (the Cloudant endpoint)
   - `host` (alternative, for legacy auth)
   - `username` and `password` (legacy auth, if not using apikey)

### Example credential structure:

```json
{
  "apikey": "aBc123XyZ...",
  "host": "1a2b3c4d-5e6f-7890-abcd-ef1234567890-bluemix.cloudant.com",
  "iam_apikey_name": "my-broker-key",
  "iam_apikey_description": "Key for service broker",
  "iam_role_crn": "crn:v1:...",
  "iam_serviceid_crn": "crn:v1:...",
  "url": "https://1a2b3c4d-5e6f-7890-abcd-ef1234567890-bluemix.cloudant.com",
  "username": "1a2b3c4d-5e6f-7890-abcd-ef1234567890-bluemix",
  "password": "xyz123..."
}
```

---

## **Step 3: Configure Environment Variables**

### Option A: Using IAM API Key (Recommended)

```bash
export CLOUDANT_URL="https://1a2b3c4d-5e6f-7890-abcd-ef1234567890-bluemix.cloudant.com"
export CLOUDANT_API_KEY="aBc123XyZ..."
export CLOUDANT_DB_NAME="service-broker"
export USE_CLOUDANT="true"
```

### Option B: Using Legacy Authentication

```bash
export CLOUDANT_URL="https://1a2b3c4d-5e6f-7890-abcd-ef1234567890-bluemix.cloudant.com"
export CLOUDANT_USERNAME="1a2b3c4d-5e6f-7890-abcd-ef1234567890-bluemix"
export CLOUDANT_PASSWORD="xyz123..."
export CLOUDANT_DB_NAME="service-broker"
export USE_CLOUDANT="true"
```

---

## **Step 4: Rebuild Docker Image**

```bash
cd c:\cp\servicebroker
docker build -t my-service-broker:latest .
```

---

## **Step 5: Run Container with Cloudant**

### PowerShell (Recommended for Windows):

```powershell
$cloudantUrl = "https://your-account.cloudant.com"
$apiKey = "your-api-key-here"

docker run --rm -p 8080:8080 `
  -e "BROKER_USERNAME=username" `
  -e "BROKER_PASSWORD=password" `
  -e "SERVICE_ID=my-service" `
  -e "PLAN_ID=standard-plan" `
  -e "CLOUDANT_URL=$cloudantUrl" `
  -e "CLOUDANT_API_KEY=$apiKey" `
  -e "CLOUDANT_DB_NAME=service-broker" `
  -e "USE_CLOUDANT=true" `
  my-service-broker:latest
```

### Bash / Shell:

```bash
docker run --rm -p 8080:8080 \
  -e "BROKER_USERNAME=username" \
  -e "BROKER_PASSWORD=password" \
  -e "SERVICE_ID=my-service" \
  -e "PLAN_ID=standard-plan" \
  -e "CLOUDANT_URL=https://your-account.cloudant.com" \
  -e "CLOUDANT_API_KEY=your-api-key-here" \
  -e "CLOUDANT_DB_NAME=service-broker" \
  -e "USE_CLOUDANT=true" \
  my-service-broker:latest
```

---

## **Step 6: Verify Cloudant Connection**

```powershell
# Check that the container started successfully
docker ps

# Check logs for connection message
docker logs <container-id>
```

Look for: `✓ Connected to Cloudant database: service-broker`

---

## **Step 7: Test Broker Endpoints**

Once running, test the broker (same as before):

```powershell
# Setup credentials
$cred = "username:password"
$encCred = [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes($cred))
$headers = @{
  "X-Broker-Api-Version" = "2.12"
  "Authorization" = "Basic $encCred"
  "Content-Type" = "application/json"
}

# Get catalog
Invoke-RestMethod -Method Get -Headers $headers -Uri http://localhost:8080/v2/catalog

# Provision instance (will now persist to Cloudant!)
$body = @{
  service_id = "my-service"
  plan_id = "standard-plan"
  organization_guid = "org-123"
  space_guid = "space-456"
} | ConvertTo-Json

Invoke-RestMethod -Method Put -Headers $headers -Body $body `
  -Uri http://localhost:8080/v2/service_instances/instance-1
```

---

## **Step 8: Monitor Cloudant Data (Optional)**

Access Cloudant dashboard to see stored data:

1. Go to [IBM Cloud Console](https://cloud.ibm.com)
2. Open your Cloudant instance
3. Click **Launch Dashboard**
4. Navigate to the `service-broker` database
5. View all documents (instances, bindings)

---

## **Switching Back to In-Memory Storage**

To revert to in-memory storage (for local testing without Cloudant):

```powershell
# Don't set USE_CLOUDANT, or set to "false"
docker run --rm -p 8080:8080 `
  -e "BROKER_USERNAME=username" `
  -e "BROKER_PASSWORD=password" `
  -e "USE_CLOUDANT=false" `
  my-service-broker:latest
```

---

## **Environment Variables Reference**

| Variable | Required | Default | Example |
|----------|----------|---------|---------|
| `USE_CLOUDANT` | No | `false` | `true` |
| `CLOUDANT_URL` | Yes (if USE_CLOUDANT=true) | — | `https://account.cloudant.com` |
| `CLOUDANT_API_KEY` | Yes (if using IAM) | — | `aBc123XyZ...` |
| `CLOUDANT_USERNAME` | Yes (if using legacy) | — | `user@example.com` |
| `CLOUDANT_PASSWORD` | Yes (if using legacy) | — | `password123` |
| `CLOUDANT_DB_NAME` | No | `service-broker` | `my-broker-db` |
| `BROKER_USERNAME` | No | `username` | `admin` |
| `BROKER_PASSWORD` | No | `password` | `securepass` |
| `SERVICE_ID` | No | `service-guid-here` | `my-service` |
| `PLAN_ID` | No | `plan-guid-here` | `standard` |

---

## **Troubleshooting**

### Connection Error: `Invalid Cloudant URL`

- Check `CLOUDANT_URL` is correct (should start with `https://`)
- Verify API key or username/password is correct

### Error: `Database does not exist`

- The broker will auto-create the database on first run
- If it fails, manually create via Cloudant dashboard or CLI

### Slow responses after provisioning

- Cloudant may need a moment to sync across regions
- This is normal for managed services

### Credentials not working

- Verify credentials in IBM Cloud Console
- Try creating a new set of credentials
- Ensure API key has proper permissions

---

## **Next Steps**

1. ✅ Broker is now using Cloudant for persistent storage
2. Deploy to IBM Cloud Code Engine (see `deploy.sh`)
3. Monitor usage in Cloudant dashboard
4. Add monitoring/alerting (optional)

---

**Questions?** Check the main [README.md](README.md) or [QUICKSTART.md](QUICKSTART.md).
