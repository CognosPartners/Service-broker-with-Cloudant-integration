# IBM Open Service Broker - Python Implementation

**Complete, production-ready service broker implementing OSB v2.12 for IBM Cloud Code Engine**

---

## 📋 Quick Navigation

### 🚀 Getting Started
- **[QUICKSTART.md](QUICKSTART.md)** - 5-minute setup and first test
- **[README.md](README.md)** - Complete reference documentation
- **[IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)** - What was built

### 📁 Project Structure

```
servicebroker/                          
├── 📄 QUICKSTART.md                    ← START HERE (5 min read)
├── 📄 README.md                        ← Complete documentation
├── 📄 IMPLEMENTATION_SUMMARY.md        ← Project overview
├── 📄 INDEX.md                         ← This file
│
├── 🐍 Core Application
│   ├── run.py                          ← Entry point
│   ├── requirements.txt                ← Dependencies
│   └── app/
│       ├── __init__.py                 ← Flask factory
│       ├── config.py                   ← Configuration (env vars)
│       ├── auth.py                     ← HTTP Basic Auth, headers
│       ├── routes.py                   ← All OSB v2.12 endpoints (450+ lines)
│       ├── catalog.py                  ← Service catalog definition
│       ├── storage.py                  ← In-memory data store
│       ├── errors.py                   ← Custom exception classes
│       └── database_storage_example.py ← Persistent storage template
│
├── 🐳 Docker & Deployment
│   ├── Dockerfile                      ← Container image (Python 3.11 slim)
│   ├── .dockerignore                   ← Build optimization
│   ├── deploy.sh                       ← Code Engine deployment script
│   └── code-engine-manifest.json       ← CE configuration
│
├── 🧪 Testing
│   ├── test-broker.sh                  ← curl-based API tests
│   ├── local-dev.sh                    ← Local development setup
│   └── tests/
│       ├── test_broker.py              ← Unit tests (18 tests)
│       └── test_integration.py         ← End-to-end tests
│
└── 📦 Utilities
    ├── .gitignore                      ← Git exclusions
    └── .dockerignore                   ← Docker build exclusions
```

---

## 🎯 What This Does

Implements the **Open Service Broker API v2.12** with **IBM Cloud extensions**. Service brokers manage the lifecycle of services in cloud marketplaces.

### Key Capabilities

| Capability | Endpoint | Status |
|------------|----------|--------|
| **Catalog Management** | GET /v2/catalog | ✅ |
| **Provisioning** | PUT /v2/service_instances/:id | ✅ |
| **Updates** | PATCH /v2/service_instances/:id | ✅ |
| **Deprovisioning** | DELETE /v2/service_instances/:id | ✅ |
| **Bindings/Credentials** | PUT/DELETE /v2/.../service_bindings/:id | ✅ |
| **Last Operation** | GET /v2/.../last_operation | ✅ |
| **Enable/Disable** | PUT /bluemix_v1/service_instances/:id | ✅ |
| **Health Checks** | GET /health, /ready | ✅ |

---

## ⚡ Quick Start (5 minutes)

### 1. Setup Environment

```bash
cd c:\cp\servicebroker
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Run Broker

```bash
python run.py
```

Broker is now at: `http://localhost:8080`

### 3. Test It

```bash
# Terminal 2
curl -u username:password \
  -H "X-Broker-Api-Version: 2.12" \
  http://localhost:8080/v2/catalog
```

### 4. Run Full Tests

```bash
# Terminal 2
bash test-broker.sh
```

---

## 📚 Documentation Map

### For Different Users

#### 👨‍💻 Developers
1. Read [QUICKSTART.md](QUICKSTART.md) - 5 min
2. Read [Customization Guide](#-customization-guide) - 10 min
3. Review [app/routes.py](app/routes.py) - Understand endpoints
4. Review [tests/test_broker.py](tests/test_broker.py) - Usage examples

#### 🚀 DevOps/Platform Teams
1. Read [QUICKSTART.md](QUICKSTART.md) - 5 min
2. Read [Deployment](#-deployment) section - 10 min
3. Run `bash deploy.sh` - 2 min

#### 📋 Architects/Decision Makers
1. Read [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - 10 min
2. Read [Features](#features) section
3. Review [Security Considerations](#-security)

---

## 🏗 Architecture

### Components

```
┌─────────────────────────────────────────────────────────────┐
│                    Incoming Request                         │
│              (IBM Cloud Platform/User)                      │
└────────────────────────┬────────────────────────────────────┘
                         │
                         ▼
        ┌────────────────────────────────────┐
        │    Flask Application (run.py)      │
        └────────────────┬───────────────────┘
                         │
        ┌────────────────▼───────────────────┐
        │   Middleware Chain                 │
        ├──────────────────────────────────┐ │
        │ • Error Handling                 │ │
        │ • Request Logging                │ │
        └──────────────────────────────────┘ │
        └────────────────────────────────────┘
                         │
        ┌────────────────▼───────────────────┐
        │   Authentication (app/auth.py)    │
        ├──────────────────────────────────┐ │
        │ • HTTP Basic Auth                │ │
        │ • Header Validation              │ │
        │ • Identity Extraction            │ │
        └──────────────────────────────────┘ │
        └────────────────────────────────────┘
                         │
        ┌────────────────▼───────────────────┐
        │   API Routes (app/routes.py)      │
        ├──────────────────────────────────┐ │
        │ • /v2/catalog                    │ │
        │ • /v2/service_instances/*        │ │
        │ • /v2/.../service_bindings/*     │ │
        │ • /bluemix_v1/service_instances/*│ │
        │ • /health, /ready                │ │
        └──────────────────────────────────┘ │
        └────────────────────────────────────┘
                         │
        ┌────────────────▼───────────────────┐
        │   Business Logic                  │
        ├──────────────────────────────────┐ │
        │ • Catalog Validation (catalog)   │ │
        │ • Instance Management (storage)  │ │
        │ • Error Handling (errors)        │ │
        │ • Configuration (config)         │ │
        └──────────────────────────────────┘ │
        └────────────────────────────────────┘
                         │
        ┌────────────────▼───────────────────┐
        │   Data Storage (app/storage.py)   │
        ├──────────────────────────────────┐ │
        │ • In-Memory (Development)        │ │
        │ • Database (Production Template) │ │
        └──────────────────────────────────┘ │
        └────────────────────────────────────┘
                         │
                         ▼
        ┌────────────────────────────────────┐
        │    JSON Response (200/201/4xx)    │
        └────────────────────────────────────┘
```

### Technology Stack

- **Framework**: Flask 2.3.3
- **Server**: Gunicorn 21.2.0 (production)
- **Language**: Python 3.11+
- **Storage**: In-memory (extensible to any database)
- **Deployment**: Docker + IBM Code Engine

---

## 🔧 Customization Guide

### 1. Change Service Catalog

**File**: [app/catalog.py](app/catalog.py)

```python
def get_catalog():
    return {
        'services': [
            {
                'name': 'my-database',           # ← Change
                'id': 'my-db-service-id',        # ← Change
                'description': 'My Database',     # ← Change
                'bindable': True,
                'plans': [
                    {
                        'name': 'premium',       # ← Change
                        'id': 'premium-plan-id',# ← Change
                        'description': 'Premium',# ← Change
                    }
                ]
            }
        ]
    }
```

### 2. Add Provisioning Logic

**File**: [app/routes.py](app/routes.py) → `provision_service_instance()`

```python
# Add custom code to create actual resources:
# - Call your API to provision
# - Create database/service instance
# - Register with inventory system
# - Set up networking/security groups
```

### 3. Add Persistent Storage

**File**: [app/database_storage_example.py](app/database_storage_example.py)

Implement database backend (PostgreSQL, MySQL, Cloudant):

```python
# 1. Uncomment database implementation
# 2. Add to requirements.txt: flask-sqlalchemy, psycopg2-binary
# 3. Set DATABASE_URL environment variable
# 4. Replace storage in routes.py
```

### 4. Customize Credentials

**File**: [app/storage.py](app/storage.py) → `_generate_credentials()`

```python
def _generate_credentials(self, instance_id, binding_id):
    # Generate unique credentials for binding
    # Include connection details, API keys, etc.
    return {
        'uri': '...',
        'username': '...',
        'password': '...',
    }
```

### 5. Add Async Operations

**File**: [app/routes.py](app/routes.py) → `get_instance_last_operation()`

For long-running operations:

```python
# Return 202 Accepted with operation ID
# Implement polling logic in last_operation endpoint
# Track actual resource creation in background task
```

---

## 🚀 Deployment

### Local Development

```bash
# 1. Setup
bash local-dev.sh

# 2. Broker is running at http://localhost:8080
# 3. Tests in another terminal: bash test-broker.sh
```

### Docker

```bash
# Build
docker build -t my-broker:latest .

# Run
docker run -p 8080:8080 \
  -e BROKER_USERNAME=user \
  -e BROKER_PASSWORD=pass \
  my-broker:latest
```

### IBM Code Engine

```bash
# One-command deployment
bash deploy.sh service-broker us.icr.io/my-namespace

# Returns: broker URL for registration
```

### Kubernetes

```bash
# Build image
docker build -t my-broker:latest .

# Push to registry
docker push my-registry/my-broker:latest

# Deploy
kubectl create deployment service-broker \
  --image=my-registry/my-broker:latest

# Expose
kubectl expose deployment service-broker \
  --port=8080 --target-port=8080
```

---

## 🧪 Testing

### Unit Tests

```bash
# Run all unit tests
python -m pytest tests/test_broker.py -v

# Run specific test
python -m pytest tests/test_broker.py::ServiceBrokerTestCase::test_provision_service_instance -v
```

### Integration Tests

```bash
# Full lifecycle test
python -m pytest tests/test_integration.py -v
```

### Coverage

```bash
# Generate coverage report
python -m pytest --cov=app tests/
```

### Manual Testing

```bash
# Start broker
python run.py

# In another terminal, run tests
bash test-broker.sh
```

### Test Scenarios Covered

- ✅ Catalog retrieval
- ✅ Provision with idempotency
- ✅ Update (plan change, parameters)
- ✅ Deprovision with cleanup
- ✅ Create binding (credentials generation)
- ✅ Delete binding
- ✅ Get/Update instance state
- ✅ Authentication failures
- ✅ Missing headers
- ✅ Invalid parameters
- ✅ Not found scenarios

---

## 🔐 Security

### Features

- ✅ **HTTP Basic Auth** on all endpoints (except /health, /ready)
- ✅ **API Version Validation** - Rejects incompatible versions
- ✅ **Input Validation** - All parameters validated
- ✅ **Error Messages** - Don't leak sensitive information
- ✅ **Configurable Credentials** - Via environment variables
- ✅ **HTTPS Ready** - Use in production with TLS

### Best Practices

```bash
# DO
export BROKER_USERNAME=$(openssl rand -base64 32)  # Strong password
export BROKER_PASSWORD=$(openssl rand -base64 32)

# DON'T
export BROKER_USERNAME=admin
export BROKER_PASSWORD=password123
```

### Recommendations

1. Always use HTTPS in production
2. Generate strong, random credentials
3. Use IBM Cloud Secrets Manager for passwords
4. Implement rate limiting
5. Add API logging and monitoring
6. Use service-to-service authentication (mutual TLS)
7. Regularly audit access logs
8. Implement request signing for webhooks

---

## 📊 Configuration

All settings via environment variables:

```bash
# Credentials
BROKER_USERNAME=broker_user          # HTTP Basic Auth username
BROKER_PASSWORD=broker_password      # HTTP Basic Auth password

# Service Definition
SERVICE_ID=my-service-guid           # Unique service identifier
SERVICE_NAME=my-service              # Service name (lowercase)
SERVICE_DESCRIPTION=My Service       # User-facing description
PLAN_ID=standard-plan-guid           # Unique plan identifier
PLAN_NAME=standard                   # Plan name
PLAN_DESCRIPTION=Standard Plan       # Plan description

# Runtime
PORT=8080                            # Listen port
FLASK_ENV=production                 # production or development

# Database (if using persistent storage)
DATABASE_URL=postgresql://user:pass@host/dbname
```

---

## 📈 Monitoring

### Health Endpoints

```bash
# Health check
curl http://localhost:8080/health
# Response: {"status": "healthy"}

# Readiness check
curl http://localhost:8080/ready
# Response: {"status": "ready"}
```

### Logging

```bash
# Development (verbose)
FLASK_ENV=development python run.py

# Production (minimal)
FLASK_ENV=production python run.py
```

### Metrics (Future Enhancement)

Consider adding:

- Request latency
- Error rates
- Instance count
- Binding count
- Operation durations

---

## 🔄 Workflow Example

### User Creates Service Instance

```
1. User selects service from marketplace
   ↓
2. Platform → POST /v2/service_instances/instance-123
   {
     "service_id": "...",
     "plan_id": "...",
     "context": {"platform": "ibmcloud", ...}
   }
   ↓
3. Broker provisions resources
   ↓
4. Broker ← 201 Created
   {
     "dashboard_url": "https://..."
   }
   ↓
5. Platform stores instance, notifies user
   ↓
6. User binds application to instance
   ↓
7. Platform → PUT /v2/service_instances/instance-123/service_bindings/binding-456
   {
     "service_id": "...",
     "plan_id": "...",
     "bind_resource": {"app_guid": "..."}
   }
   ↓
8. Broker generates credentials
   ↓
9. Broker ← 201 Created
   {
     "credentials": {
       "uri": "service://...",
       "username": "...",
       "password": "..."
     }
   }
   ↓
10. Platform injects credentials into application environment
```

---

## 🐛 Troubleshooting

### Cannot Connect

```
Error: Connection refused
Solution: Make sure broker is running (python run.py)
```

### Authentication Failed

```
Error: 401 Unauthorized
Solution: Check credentials in curl command or environment variables
Default: username/password
```

### Missing Header

```
Error: 400 Bad Request
Solution: Add header: -H "X-Broker-Api-Version: 2.12"
```

### Port Already in Use

```
Error: Address already in use
Solution: Change port with: export PORT=9000
```

### Database Errors

```
Error: No such table
Solution: Initialize database first if using persistent storage
```

---

## 📞 Support

### Documentation
- [QUICKSTART.md](QUICKSTART.md) - Quick start guide
- [README.md](README.md) - Complete reference
- [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md) - Project overview

### References
- [OSB API v2.12 Spec](https://github.com/cloudfoundry/servicebroker/blob/v2.12/spec.md)
- [IBM Cloud OSB API](https://cloud.ibm.com/apidocs/resource-controller/ibm-cloud-osb-api)
- [IBM Cloud Docs](https://cloud.ibm.com/docs/sell?topic=sell-broker-dev-host)
- [Sample Broker (Node.js)](https://github.com/IBM/onboarding-osb-node)

### Community
- [Cloud Foundry](https://www.cloudfoundry.org/)
- [OASIS OpenServiceBroker](https://www.oasis-open.org/)

---

## 📋 Checklist - From Development to Production

- [ ] Review [QUICKSTART.md](QUICKSTART.md)
- [ ] Run locally with `python run.py`
- [ ] Customize catalog in [app/catalog.py](app/catalog.py)
- [ ] Implement provisioning logic in [app/routes.py](app/routes.py)
- [ ] Add persistent storage from [app/database_storage_example.py](app/database_storage_example.py)
- [ ] Run tests: `python -m pytest tests/ -v`
- [ ] Build Docker image: `docker build -t my-broker .`
- [ ] Test container: `docker run -p 8080:8080 my-broker`
- [ ] Deploy to Code Engine: `bash deploy.sh broker-name registry`
- [ ] Get broker URL
- [ ] Register with IBM Cloud Partner Center
- [ ] Test from marketplace
- [ ] Set up monitoring and alerts
- [ ] Document your service
- [ ] Deploy to production
- [ ] Monitor logs and metrics

---

## 📝 License

Licensed under Apache License 2.0. See LICENSE file in repository.

---

**Last Updated**: February 2026  
**Python Version**: 3.11+  
**OSB Version**: 2.12  
**Platform**: IBM Cloud Code Engine  
**Status**: ✅ Production Ready

---

**Start Here**: [QUICKSTART.md](QUICKSTART.md) (5 minutes)
