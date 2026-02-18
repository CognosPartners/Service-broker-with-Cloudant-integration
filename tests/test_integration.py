"""
Integration tests for service broker operations
"""
import unittest
import json
import base64
from app import create_app
from app.storage import instance_storage


class ServiceBrokerIntegrationTests(unittest.TestCase):
    """Integration tests for full workflow"""
    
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
        credentials = base64.b64encode(
            f'{self.username}:{self.password}'.encode()
        ).decode()
        return {
            'Authorization': f'Basic {credentials}',
            'X-Broker-Api-Version': '2.12',
            'Content-Type': 'application/json'
        }
    
    def test_full_service_lifecycle(self):
        """Test complete service instance lifecycle"""
        instance_id = 'lifecycle-test-instance'
        binding_id = 'lifecycle-test-binding'
        
        # 1. Get catalog
        response = self.client.get('/v2/catalog', headers=self.get_auth_headers())
        self.assertEqual(response.status_code, 200)
        catalog = json.loads(response.data)
        service = catalog['services'][0]
        plan = service['plans'][0]
        
        # 2. Provision instance
        provision_data = {
            'service_id': service['id'],
            'plan_id': plan['id'],
            'parameters': {'key': 'value'},
            'context': {
                'platform': 'ibmcloud',
                'account_id': 'test-account'
            }
        }
        
        response = self.client.put(
            f'/v2/service_instances/{instance_id}',
            headers=self.get_auth_headers(),
            data=json.dumps(provision_data)
        )
        self.assertEqual(response.status_code, 201)
        provision_result = json.loads(response.data)
        self.assertIn('dashboard_url', provision_result)
        
        # 3. Create binding
        binding_data = {
            'service_id': service['id'],
            'plan_id': plan['id'],
            'bind_resource': {'app_guid': 'app-123'},
            'parameters': {}
        }
        
        response = self.client.put(
            f'/v2/service_instances/{instance_id}/service_bindings/{binding_id}',
            headers=self.get_auth_headers(),
            data=json.dumps(binding_data)
        )
        self.assertEqual(response.status_code, 201)
        binding_result = json.loads(response.data)
        self.assertIn('credentials', binding_result)
        credentials = binding_result['credentials']
        self.assertIn('uri', credentials)
        
        # 4. Get instance state
        response = self.client.get(
            f'/bluemix_v1/service_instances/{instance_id}',
            headers=self.get_auth_headers()
        )
        self.assertEqual(response.status_code, 200)
        state = json.loads(response.data)
        self.assertTrue(state['enabled'])
        self.assertTrue(state['active'])
        
        # 5. Update instance
        update_data = {
            'service_id': service['id'],
            'parameters': {'key': 'updated_value'}
        }
        
        response = self.client.patch(
            f'/v2/service_instances/{instance_id}',
            headers=self.get_auth_headers(),
            data=json.dumps(update_data)
        )
        self.assertEqual(response.status_code, 200)
        
        # 6. Disable instance
        disable_data = {
            'enabled': False,
            'reason_code': 'IBMCLOUD_ACCT_SUSPEND'
        }
        
        response = self.client.put(
            f'/bluemix_v1/service_instances/{instance_id}',
            headers=self.get_auth_headers(),
            data=json.dumps(disable_data)
        )
        self.assertEqual(response.status_code, 200)
        state = json.loads(response.data)
        self.assertFalse(state['enabled'])
        
        # 7. Re-enable instance
        enable_data = {
            'enabled': True,
            'reason_code': 'IBMCLOUD_ACCT_ACTIVATE'
        }
        
        response = self.client.put(
            f'/bluemix_v1/service_instances/{instance_id}',
            headers=self.get_auth_headers(),
            data=json.dumps(enable_data)
        )
        self.assertEqual(response.status_code, 200)
        state = json.loads(response.data)
        self.assertTrue(state['enabled'])
        
        # 8. Delete binding
        response = self.client.delete(
            f'/v2/service_instances/{instance_id}/service_bindings/{binding_id}?service_id={service["id"]}&plan_id={plan["id"]}',
            headers=self.get_auth_headers()
        )
        self.assertEqual(response.status_code, 200)
        
        # 9. Deprovision instance
        response = self.client.delete(
            f'/v2/service_instances/{instance_id}?service_id={service["id"]}&plan_id={plan["id"]}',
            headers=self.get_auth_headers()
        )
        self.assertEqual(response.status_code, 200)
        
        # 10. Verify instance is gone
        response = self.client.delete(
            f'/v2/service_instances/{instance_id}?service_id={service["id"]}&plan_id={plan["id"]}',
            headers=self.get_auth_headers()
        )
        self.assertEqual(response.status_code, 410)


if __name__ == '__main__':
    unittest.main()
