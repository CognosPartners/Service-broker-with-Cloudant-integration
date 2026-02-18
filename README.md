# IBM Open Service Broker - Python Implementation

A production-ready Python implementation of the Open Service Broker API (v2.12) for IBM Cloud Code Engine.

## Overview

This service broker implements the complete Open Service Broker API specification with support for:

- **Service Provisioning**: Create, update, and deprovision service instances
- **Service Binding**: Bind and unbind applications to service instances
- **Asynchronous Operations**: Support for long-running operations with polling
- **IBM Cloud Extensions**: Enable/disable service instances (account suspension support)
- **HTTP Basic Authentication**: Secure endpoints with username/password
- **Health Checks**: Container orchestration ready with health and readiness endpoints

## Architecture

```
servicebroker/
├── app/
│   ├── __init__.py           # Flask app factory
│   ├── config.py             # Configuration management
│   ├── auth.py               # Authentication decorators
│   ├── errors.py             # Custom exception classes
│   ├── storage.py            # In-memory data storage
│   ├── catalog.py            # Service catalog definition
│   └── routes.py             # API endpoint implementations
├── tests/
│   └── test_broker.py        # Unit tests
├── run.py                    # Application entry point
├── requirements.txt          # Python dependencies
├── Dockerfile                # Container image definition
├── .dockerignore             # Docker build exclusions
├── .gitignore                # Git exclusions
└── README.md                 # This file
```

## Quick Start

### Local Development

1. **Clone the repository**
   ```bash
   cd c:\cp\servicebroker
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**
   ```bash
   python run.py
   ```

   The broker will start on `http://localhost:8080`

5. **Run tests**
   ```bash
   python -m pytest tests/
   ```

### Docker Deployment

1. **Build the image**
   ```bash
   docker build -t my-service-broker:latest .
   ```

2. **Run the container**
   ```bash
   docker run -p 8080:8080 \
     -e BROKER_USERNAME=broker_user \
     -e BROKER_PASSWORD=broker_password \
     my-service-broker:latest
   ```

### IBM Code Engine Deployment

1. **Build and push image to registry**
   ```bash
   docker build -t <registry>/my-service-broker:latest .
   docker push <registry>/my-service-broker:latest
   ```

2. **Create Code Engine application**
   ```bash
   ibmcloud ce app create --name service-broker \
     --image <registry>/my-service-broker:latest \
     --port 8080 \
     --env BROKER_USERNAME=broker_user \
     --env BROKER_PASSWORD=broker_password \
     --env SERVICE_ID=my-service-id \
     --env SERVICE_NAME=my-service \
     --env PLAN_ID=my-plan-id \
     --env PLAN_NAME=standard
   ```

3. **Get the broker URL**
   ```bash
   ibmcloud ce app get --name service-broker --output url
   ```

## Configuration

Configure the broker using environment variables:

| Variable | Default | Description |
|----------|---------|-------------|
| `PORT` | 8080 | Port to listen on |
| `BROKER_USERNAME` | username | Basic auth username |
| `BROKER_PASSWORD` | password | Basic auth password |
| `SERVICE_ID` | service-guid-here | Service unique identifier |
| `SERVICE_NAME` | example-service | Service name (lowercase, no spaces) |
| `SERVICE_DESCRIPTION` | Example Service Broker | Service description |
| `PLAN_ID` | plan-guid-here | Plan unique identifier |
| `PLAN_NAME` | standard | Plan name |
| `PLAN_DESCRIPTION` | Standard Plan | Plan description |
| `FLASK_ENV` | production | Flask environment (development/production) |

## API Endpoints

### Catalog Management

**GET /v2/catalog** - Get service catalog
```bash
curl -u username:password \
  -H "X-Broker-Api-Version: 2.12" \
  http://localhost:8080/v2/catalog
```

### Service Instances

**PUT /v2/service_instances/:instance_id** - Provision instance
```bash
curl -u username:password \
  -H "X-Broker-Api-Version: 2.12" \
  -H "Content-Type: application/json" \
  -d '{
    "service_id": "service-id",
    "plan_id": "plan-id",
    "context": {
      "platform": "ibmcloud",
      "account_id": "account-id"
    },
    "parameters": {}
  }' \
  http://localhost:8080/v2/service_instances/instance-123
```

**PATCH /v2/service_instances/:instance_id** - Update instance
```bash
curl -u username:password -X PATCH \
  -H "X-Broker-Api-Version: 2.12" \
  -H "Content-Type: application/json" \
  -d '{
    "service_id": "service-id",
    "plan_id": "new-plan-id",
    "parameters": {}
  }' \
  http://localhost:8080/v2/service_instances/instance-123
```

**DELETE /v2/service_instances/:instance_id** - Deprovision instance
```bash
curl -u username:password -X DELETE \
  -H "X-Broker-Api-Version: 2.12" \
  "http://localhost:8080/v2/service_instances/instance-123?service_id=service-id&plan_id=plan-id"
```

**GET /v2/service_instances/:instance_id/last_operation** - Get operation status
```bash
curl -u username:password \
  -H "X-Broker-Api-Version: 2.12" \
  "http://localhost:8080/v2/service_instances/instance-123/last_operation?service_id=service-id&plan_id=plan-id"
```

### Service Bindings

**PUT /v2/service_instances/:instance_id/service_bindings/:binding_id** - Create binding
```bash
curl -u username:password \
  -H "X-Broker-Api-Version: 2.12" \
  -H "Content-Type: application/json" \
  -d '{
    "service_id": "service-id",
    "plan_id": "plan-id",
    "bind_resource": {
      "app_guid": "app-id"
    },
    "parameters": {}
  }' \
  http://localhost:8080/v2/service_instances/instance-123/service_bindings/binding-456
```

**DELETE /v2/service_instances/:instance_id/service_bindings/:binding_id** - Delete binding
```bash
curl -u username:password -X DELETE \
  -H "X-Broker-Api-Version: 2.12" \
  "http://localhost:8080/v2/service_instances/instance-123/service_bindings/binding-456?service_id=service-id&plan_id=plan-id"
```

### IBM Cloud Extensions

**GET /bluemix_v1/service_instances/:instance_id** - Get instance state
```bash
curl -u username:password \
  -H "X-Broker-Api-Version: 2.12" \
  "http://localhost:8080/bluemix_v1/service_instances/instance-123"
```

**PUT /bluemix_v1/service_instances/:instance_id** - Update instance state
```bash
curl -u username:password \
  -H "X-Broker-Api-Version: 2.12" \
  -H "Content-Type: application/json" \
  -d '{
    "enabled": false,
    "reason_code": "IBMCLOUD_ACCT_SUSPEND"
  }' \
  http://localhost:8080/bluemix_v1/service_instances/instance-123
```

### Health Checks

**GET /health** - Health check (no auth required)
```bash
curl http://localhost:8080/health
```

**GET /ready** - Readiness check (no auth required)
```bash
curl http://localhost:8080/ready
```

## Storage

Currently, the broker uses in-memory storage for instances and bindings. This is suitable for development and testing. For production use, implement persistent storage:

1. **Replace `app/storage.py`** with a database-backed implementation
2. **Options**: PostgreSQL, MongoDB, IBM Cloudant, etc.
3. **Example**: See the storage module for the interface contract

## Testing

Run the test suite:

```bash
# All tests
python -m pytest tests/

# Specific test file
python -m pytest tests/test_broker.py

# With coverage
python -m pytest --cov=app tests/

# Verbose output
python -m pytest -v tests/
```

## Extending the Broker

### Add a New Service

Edit `app/catalog.py` and update `get_catalog()`:

```python
{
    'name': 'my-new-service',
    'id': 'my-service-guid',
    'description': 'My Service',
    'bindable': True,
    'plans': [
        {
            'name': 'premium',
            'id': 'premium-plan-guid',
            'description': 'Premium Plan',
            'free': False
        }
    ]
}
```

### Add Custom Provisioning Logic

Edit `app/routes.py` and modify the `provision_service_instance()` function:

```python
@api_bp.route('/service_instances/<instance_id>', methods=['PUT'])
@require_auth
@check_api_version
def provision_service_instance(instance_id):
    # Add custom provisioning logic here
    # e.g., call external API, create resources, etc.
    pass
```

### Implement Asynchronous Operations

Return `202 Accepted` with an operation ID:

```python
return jsonify({
    'operation': 'provision_task_123'
}), 202
```

Then implement the polling in `get_instance_last_operation()`.

## Monitoring and Logging

The broker includes comprehensive logging. Configure log levels via environment:

```bash
export FLASK_ENV=development  # Verbose logging
export FLASK_ENV=production   # Minimal logging
```

View logs in container:

```bash
docker logs <container-id>
```

For Code Engine:

```bash
ibmcloud ce app logs --name service-broker
```

## Security Considerations

1. **Always use HTTPS** in production
2. **Generate strong credentials** for broker authentication
3. **Validate all inputs** (implemented via decorators)
4. **Store sensitive data** in secure vaults (not environment variables)
5. **Implement rate limiting** for production deployments
6. **Use signed/encrypted tokens** for bindings
7. **Audit all operations** for compliance

## Compliance

This broker implements the **Open Service Broker API v2.12** specification:

- ✅ Catalog Management
- ✅ Provisioning (Synchronous)
- ✅ Updating Service Instances
- ✅ Deprovisioning
- ✅ Service Bindings (Credentials)
- ✅ Last Operation Polling
- ✅ HTTP Basic Authentication
- ✅ IBM Cloud Extensions (Enable/Disable)

## References

- [Open Service Broker API v2.12](https://github.com/cloudfoundry/servicebroker/blob/v2.12/spec.md)
- [IBM Cloud Open Service Broker API](https://cloud.ibm.com/apidocs/resource-controller/ibm-cloud-osb-api)
- [Developing Service Brokers for IBM Cloud](https://cloud.ibm.com/docs/sell?topic=sell-broker-dev-host)
- [IBM Node.js Service Broker Sample](https://github.com/IBM/onboarding-osb-node)

## License

Licensed under the Apache License, Version 2.0. See LICENSE file for details.

## Support

For issues, feature requests, or questions:

1. Check the [API documentation](https://cloud.ibm.com/apidocs/resource-controller/ibm-cloud-osb-api)
2. Review [test cases](tests/test_broker.py) for usage examples
3. Submit issues to the repository

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Add tests for new functionality
4. Submit a pull request

---

**Last Updated**: February 2026  
**Python Version**: 3.11+  
**Flask Version**: 2.3+
