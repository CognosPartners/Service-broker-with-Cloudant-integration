"""
Unit tests for the Service Broker
"""
import unittest
import json
from app import create_app
from app.storage import instance_storage


class ServiceBrokerTestCase(unittest.TestCase):
    """Test case for service broker endpoints"""
    
    def setUp(self):
        """Set up test client"""
        self.app = create_app()
        self.app.config['TESTING'] = True
        self.client = self.app.test_client()
        
        # Clear storage
        instance_storage.instances = {}
        
        # Test credentials
        self.username = 'username'
        self.password = 'password'
    
    def get_auth_headers(self):
        """Get basic auth headers"""
        import base64
        credentials = base64.b64encode(
            f'{self.username}:{self.password}'.encode()
        ).decode()
        return {
            'Authorization': f'Basic {credentials}',
            'X-Broker-Api-Version': '2.12',
            'Content-Type': 'application/json'
        }
    
    # ========================================================================
    # Catalog Tests
    # ========================================================================
    
    def test_get_catalog(self):
        """Test GET /v2/catalog"""
        response = self.client.get(
            '/v2/catalog',
            headers=self.get_auth_headers()
        )
        
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        
        self.assertIn('services', data)
        self.assertTrue(len(data['services']) > 0)
        
        service = data['services'][0]
        self.assertIn('name', service)
        self.assertIn('id', service)
        self.assertIn('plans', service)
        self.assertTrue(len(service['plans']) > 0)
    
    def test_catalog_requires_auth(self):
        """Test that catalog endpoint requires authentication"""
        response = self.client.get(
            '/v2/catalog',
            headers={'X-Broker-Api-Version': '2.12'}
        )
        
        self.assertEqual(response.status_code, 401)
    
    def test_catalog_requires_api_version(self):
        """Test that catalog endpoint requires API version header"""
        response = self.client.get(
            '/v2/catalog',
            headers={
                'Authorization': 'Basic dXNlcm5hbWU6cGFzc3dvcmQ=',
            }
        )
        
        self.assertEqual(response.status_code, 400)
    
    # ========================================================================
    # Provision Tests
    # ========================================================================
    
    def test_provision_service_instance(self):
        """Test PUT /v2/service_instances/:instance_id"""
        instance_id = 'test-instance-123'
        
        payload = {
            'service_id': 'service-guid-here',
            'plan_id': 'plan-guid-here',
            'parameters': {'key': 'value'},
            'context': {
                'platform': 'ibmcloud',
                'account_id': 'test-account'
            }
        }
        
        response = self.client.put(
            f'/v2/service_instances/{instance_id}',
            headers=self.get_auth_headers(),
            data=json.dumps(payload)
        )
        
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertIn('dashboard_url', data)
        
        # Verify instance was created
        instance = instance_storage.get_instance(instance_id)
        self.assertIsNotNone(instance)
        self.assertEqual(instance['service_id'], 'service-guid-here')
        self.assertEqual(instance['plan_id'], 'plan-guid-here')
    
    def test_provision_idempotent(self):
        """Test that provisioning is idempotent"""
        instance_id = 'test-instance-123'
        
        payload = {
            'service_id': 'service-guid-here',
            'plan_id': 'plan-guid-here'
        }
        
        # First provision
        response1 = self.client.put(
            f'/v2/service_instances/{instance_id}',
            headers=self.get_auth_headers(),
            data=json.dumps(payload)
        )
        self.assertEqual(response1.status_code, 201)
        
        # Second provision (same parameters)
        response2 = self.client.put(
            f'/v2/service_instances/{instance_id}',
            headers=self.get_auth_headers(),
            data=json.dumps(payload)
        )
        self.assertEqual(response2.status_code, 200)
    
    def test_provision_missing_service_id(self):
        """Test provisioning with missing service_id"""
        instance_id = 'test-instance-123'
        
        payload = {
            'plan_id': 'plan-guid-here'
        }
        
        response = self.client.put(
            f'/v2/service_instances/{instance_id}',
            headers=self.get_auth_headers(),
            data=json.dumps(payload)
        )
        
        self.assertEqual(response.status_code, 400)
    
    # ========================================================================
    # Update Tests
    # ========================================================================
    
    def test_update_service_instance(self):
        """Test PATCH /v2/service_instances/:instance_id"""
        instance_id = 'test-instance-123'
        
        # First provision
        provision_payload = {
            'service_id': 'service-guid-here',
            'plan_id': 'plan-guid-here'
        }
        
        self.client.put(
            f'/v2/service_instances/{instance_id}',
            headers=self.get_auth_headers(),
            data=json.dumps(provision_payload)
        )
        
        # Then update
        update_payload = {
            'service_id': 'service-guid-here',
            'plan_id': 'plan-guid-here',
            'parameters': {'updated_key': 'updated_value'}
        }
        
        response = self.client.patch(
            f'/v2/service_instances/{instance_id}',
            headers=self.get_auth_headers(),
            data=json.dumps(update_payload)
        )
        
        self.assertEqual(response.status_code, 200)
        
        # Verify update
        instance = instance_storage.get_instance(instance_id)
        self.assertEqual(instance['parameters']['updated_key'], 'updated_value')
    
    # ========================================================================
    # Deprovision Tests
    # ========================================================================
    
    def test_deprovision_service_instance(self):
        """Test DELETE /v2/service_instances/:instance_id"""
        instance_id = 'test-instance-123'
        
        # First provision
        provision_payload = {
            'service_id': 'service-guid-here',
            'plan_id': 'plan-guid-here'
        }
        
        self.client.put(
            f'/v2/service_instances/{instance_id}',
            headers=self.get_auth_headers(),
            data=json.dumps(provision_payload)
        )
        
        # Then deprovision
        response = self.client.delete(
            f'/v2/service_instances/{instance_id}?service_id=service-guid-here&plan_id=plan-guid-here',
            headers=self.get_auth_headers()
        )
        
        self.assertEqual(response.status_code, 200)
        
        # Verify instance was deleted
        instance = instance_storage.get_instance(instance_id)
        self.assertIsNone(instance)
    
    def test_deprovision_nonexistent_instance(self):
        """Test deprovisioning a nonexistent instance"""
        response = self.client.delete(
            '/v2/service_instances/nonexistent?service_id=service-guid-here&plan_id=plan-guid-here',
            headers=self.get_auth_headers()
        )
        
        self.assertEqual(response.status_code, 410)
    
    # ========================================================================
    # Binding Tests
    # ========================================================================
    
    def test_create_service_binding(self):
        """Test PUT /v2/service_instances/:instance_id/service_bindings/:binding_id"""
        instance_id = 'test-instance-123'
        binding_id = 'test-binding-456'
        
        # First provision an instance
        provision_payload = {
            'service_id': 'service-guid-here',
            'plan_id': 'plan-guid-here'
        }
        
        self.client.put(
            f'/v2/service_instances/{instance_id}',
            headers=self.get_auth_headers(),
            data=json.dumps(provision_payload)
        )
        
        # Then create binding
        binding_payload = {
            'service_id': 'service-guid-here',
            'plan_id': 'plan-guid-here',
            'bind_resource': {
                'app_guid': 'app-123'
            }
        }
        
        response = self.client.put(
            f'/v2/service_instances/{instance_id}/service_bindings/{binding_id}',
            headers=self.get_auth_headers(),
            data=json.dumps(binding_payload)
        )
        
        self.assertEqual(response.status_code, 201)
        data = json.loads(response.data)
        self.assertIn('credentials', data)
        self.assertIn('uri', data['credentials'])
    
    def test_delete_service_binding(self):
        """Test DELETE /v2/service_instances/:instance_id/service_bindings/:binding_id"""
        instance_id = 'test-instance-123'
        binding_id = 'test-binding-456'
        
        # First provision and bind
        provision_payload = {
            'service_id': 'service-guid-here',
            'plan_id': 'plan-guid-here'
        }
        
        self.client.put(
            f'/v2/service_instances/{instance_id}',
            headers=self.get_auth_headers(),
            data=json.dumps(provision_payload)
        )
        
        binding_payload = {
            'service_id': 'service-guid-here',
            'plan_id': 'plan-guid-here'
        }
        
        self.client.put(
            f'/v2/service_instances/{instance_id}/service_bindings/{binding_id}',
            headers=self.get_auth_headers(),
            data=json.dumps(binding_payload)
        )
        
        # Then delete binding
        response = self.client.delete(
            f'/v2/service_instances/{instance_id}/service_bindings/{binding_id}?service_id=service-guid-here&plan_id=plan-guid-here',
            headers=self.get_auth_headers()
        )
        
        self.assertEqual(response.status_code, 200)
        
        # Verify binding was deleted
        binding = instance_storage.get_binding(instance_id, binding_id)
        self.assertIsNone(binding)
    
    # ========================================================================
    # Health Checks
    # ========================================================================
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = self.client.get('/health')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'healthy')
    
    def test_readiness_check(self):
        """Test readiness check endpoint"""
        response = self.client.get('/ready')
        self.assertEqual(response.status_code, 200)
        data = json.loads(response.data)
        self.assertEqual(data['status'], 'ready')


if __name__ == '__main__':
    unittest.main()
