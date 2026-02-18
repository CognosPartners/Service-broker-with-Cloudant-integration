"""
In-memory storage for service instances and bindings
In production, this should be replaced with a persistent database
"""
from datetime import datetime


class ServiceInstanceStorage:
    """In-memory storage for service instances"""
    
    def __init__(self):
        self.instances = {}
    
    def create_instance(self, instance_id, service_id, plan_id, parameters=None, context=None):
        """Create a new service instance"""
        self.instances[instance_id] = {
            'id': instance_id,
            'service_id': service_id,
            'plan_id': plan_id,
            'parameters': parameters or {},
            'context': context or {},
            'bindings': {},
            'created_at': datetime.utcnow().isoformat(),
            'updated_at': datetime.utcnow().isoformat(),
            'status': 'provisioned',
            'enabled': True,
            'active': True
        }
        return self.instances[instance_id]
    
    def get_instance(self, instance_id):
        """Get a service instance"""
        return self.instances.get(instance_id)
    
    def update_instance(self, instance_id, plan_id=None, parameters=None):
        """Update a service instance"""
        if instance_id not in self.instances:
            return None
        
        if plan_id:
            self.instances[instance_id]['plan_id'] = plan_id
        
        if parameters is not None:
            self.instances[instance_id]['parameters'] = parameters
        
        self.instances[instance_id]['updated_at'] = datetime.utcnow().isoformat()
        return self.instances[instance_id]
    
    def delete_instance(self, instance_id):
        """Delete a service instance"""
        if instance_id in self.instances:
            del self.instances[instance_id]
            return True
        return False
    
    def instance_exists(self, instance_id):
        """Check if instance exists"""
        return instance_id in self.instances
    
    def enable_instance(self, instance_id, enabled=True):
        """Enable or disable an instance"""
        if instance_id in self.instances:
            self.instances[instance_id]['enabled'] = enabled
            self.instances[instance_id]['active'] = enabled
            return self.instances[instance_id]
        return None
    
    def create_binding(self, instance_id, binding_id, plan_id, service_id, bind_resource=None, parameters=None):
        """Create a service binding"""
        if instance_id not in self.instances:
            return None
        
        binding = {
            'id': binding_id,
            'instance_id': instance_id,
            'service_id': service_id,
            'plan_id': plan_id,
            'bind_resource': bind_resource or {},
            'parameters': parameters or {},
            'credentials': self._generate_credentials(instance_id, binding_id),
            'created_at': datetime.utcnow().isoformat()
        }
        
        self.instances[instance_id]['bindings'][binding_id] = binding
        return binding
    
    def get_binding(self, instance_id, binding_id):
        """Get a service binding"""
        if instance_id in self.instances:
            return self.instances[instance_id]['bindings'].get(binding_id)
        return None
    
    def delete_binding(self, instance_id, binding_id):
        """Delete a service binding"""
        if instance_id in self.instances:
            if binding_id in self.instances[instance_id]['bindings']:
                del self.instances[instance_id]['bindings'][binding_id]
                return True
        return False
    
    def binding_exists(self, instance_id, binding_id):
        """Check if binding exists"""
        if instance_id in self.instances:
            return binding_id in self.instances[instance_id]['bindings']
        return False
    
    def _generate_credentials(self, instance_id, binding_id):
        """Generate credentials for a binding"""
        return {
            'uri': f'service://{instance_id}:{binding_id}@example.com:5432/db',
            'hostname': 'example.com',
            'port': 5432,
            'username': f'user_{binding_id[:8]}',
            'password': f'pass_{binding_id[:8]}',
            'database': f'db_{instance_id[:8]}'
        }


# Global storage instance
instance_storage = ServiceInstanceStorage()
