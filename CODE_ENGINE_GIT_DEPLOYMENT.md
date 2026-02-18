# Deploy Service Broker to Code Engine from Git

This guide shows how to deploy directly from a Git repository to IBM Code Engine without manually building and pushing Docker images.

---

## **Prerequisites**

1. **IBM Cloud Account** with Code Engine enabled
2. **IBM Cloud CLI** installed
3. **Git repository** with the service broker code pushed to GitHub/GitLab/Bitbucket
4. **IBM Cloudant** instance provisioned
5. **Dockerfile** in the repository root (already included)

---

## **Step 1: Push Code to Git Repository**

First, ensure your code is in a Git repository:

```bash
cd c:\cp\servicebroker

# Initialize git repo (if not already done)
git init
git add .
git commit -m "Service broker with Cloudant integration"

# Add remote (replace with your repo URL)
git remote add origin https://github.com/<your-username>/service-broker.git

# Push to repository
git push -u origin main
```

---

## **Step 2: Authenticate with IBM Cloud**

```bash
ibmcloud login --sso
ibmcloud target -r <region>  # e.g., us-south
```

---

## **Step 3: Create Code Engine Project**

```bash
ibmcloud ce project create --name service-broker-project
ibmcloud ce project select --name service-broker-project
```

---

## **Step 4: Create Secrets for Credentials**

```bash
# Cloudant credentials
ibmcloud ce secret create \
  --name cloudant-secret \
  --from-literal CLOUDANT_URL="https://<account>.cloudantnosqldb.appdomain.cloud" \
  --from-literal CLOUDANT_API_KEY="<your-api-key>" \
  --from-literal CLOUDANT_DB_NAME="service-broker"

# Broker credentials
ibmcloud ce secret create \
  --name broker-secret \
  --from-literal BROKER_USERNAME="<username>" \
  --from-literal BROKER_PASSWORD="<password>"
```

---

## **Step 5: Create Config Map**

```bash
ibmcloud ce configmap create \
  --name broker-config \
  --from-literal SERVICE_ID="my-service" \
  --from-literal PLAN_ID="standard-plan" \
  --from-literal USE_CLOUDANT="true"
```

---

## **Step 6: Deploy from Git (Source-to-Image)**

Code Engine will automatically clone the repo, build the image using your Dockerfile, and deploy it.

### **Option A: Public Git Repository (No Authentication)**

```bash
ibmcloud ce app create \
  --name service-broker \
  --source https://github.com/<your-username>/service-broker.git \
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

### **Option B: Private Git Repository (With Authentication)**

First, create a secret for Git credentials:

```bash
ibmcloud ce secret create \
  --name git-secret \
  --from-literal SSH_KEY="$(cat ~/.ssh/id_rsa)" \
  --from-literal SSH_KEY_PASSPHRASE="<passphrase-if-any>"
```

Or use a personal access token:

```bash
ibmcloud ce secret create \
  --name git-secret \
  --from-literal HTTPS_TOKEN="<github-personal-access-token>"
```

Then deploy with Git secret:

```bash
ibmcloud ce app create \
  --name service-broker \
  --source https://github.com/<your-username>/service-broker.git \
  --source-secret git-secret \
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

---

## **Step 7: Specify a Branch or Commit (Optional)**

By default, Code Engine uses the `main` branch. To use a different branch or commit:

```bash
ibmcloud ce app create \
  --name service-broker \
  --source https://github.com/<your-username>/service-broker.git@develop \
  --port 8080 \
  ... (other parameters)
```

---

## **Step 8: Wait for Build and Deployment**

Monitor the build and deployment:

```bash
# Check build status
ibmcloud ce build list

# Check app status
ibmcloud ce app get --name service-broker
```

Watch logs during build and deployment:

```bash
ibmcloud ce app logs --name service-broker --follow
```

---

## **Step 9: Verify Deployment**

Get the application URL:

```bash
ibmcloud ce app get --name service-broker --output url
```

Test the health endpoint:

```bash
curl https://service-broker.c.<region>.codeengine.cloud/health
```

Test the catalog endpoint:

```bash
curl -X GET https://service-broker.c.<region>.codeengine.cloud/v2/catalog \
  -H "X-Broker-Api-Version: 2.12" \
  -H "Authorization: Basic $(echo -n 'username:password' | base64)"
```

---

## **Step 10: Update Application (Redeploy from Git)**

When you push new code to Git, redeploy:

```bash
# Update app to pull latest from Git
ibmcloud ce app update \
  --name service-broker \
  --source https://github.com/<your-username>/service-broker.git
```

Code Engine will:
1. Clone the latest code from Git
2. Build a new Docker image using the Dockerfile
3. Deploy the new image

---

## **Advantages of Git-based Deployment**

✅ **No manual Docker commands** — No need to build/push locally  
✅ **Automatic rebuilds** — Redeploy just by updating Git and running the command  
✅ **Integrated CI/CD** — Works with GitHub Actions, GitLab CI, etc. (optional)  
✅ **Version control** — All code changes tracked in Git  
✅ **Source transparency** — Code is always in a Git repository  

---

## **Disadvantages**

❌ **Build time** — Building on Code Engine takes longer than pre-built images  
❌ **Build resources** — Uses Code Engine resources for building  

---

## **Enable Automatic Deployments with Webhooks (Advanced)**

To redeploy automatically when you push to Git, set up a webhook:

```bash
# Get the Code Engine build webhook URL
ibmcloud ce build get --name service-broker-build --output=jsonpath='{.status.spec.output_secret}'

# In GitHub:
# 1. Go to Settings → Webhooks
# 2. Click "Add webhook"
# 3. Paste the webhook URL
# 4. Set Content type to application/json
# 5. Select "Push events"
```

---

## **Dockerfile Considerations**

Ensure your Dockerfile includes:

```dockerfile
FROM python:3.11-slim
WORKDIR /app
RUN pip install --upgrade pip setuptools wheel
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 8080
CMD ["gunicorn", "-w", "4", "-b", "0.0.0.0:8080", "run:app"]
```

Code Engine will automatically detect and use this file.

---

## **Troubleshooting**

### Build fails with "Dockerfile not found"
- Ensure `Dockerfile` exists in the repository root
- Check file spelling (case-sensitive on Linux)

### Build fails with "pip install" errors
- Verify `requirements.txt` has correct package versions
- Check internet connectivity in Code Engine

### Can't access private repository
- Verify Git secret credentials are correct
- For SSH keys, ensure public key is added to your Git provider

### Deployment stays in "Building" state
- Check logs: `ibmcloud ce app logs --name service-broker --follow`
- May take 5-10 minutes for large builds

---

## **Full Example Workflow**

```bash
# 1. Make code changes locally
# 2. Commit and push to Git
git add .
git commit -m "Add new feature"
git push origin main

# 3. Update Code Engine app
ibmcloud ce app update --name service-broker --source https://github.com/<user>/service-broker.git

# 4. Monitor deployment
ibmcloud ce app logs --name service-broker --follow

# 5. Verify
curl https://service-broker.c.<region>.codeengine.cloud/health
```

---

**Next Steps:** Follow this guide to deploy your service broker directly from Git to Code Engine!
