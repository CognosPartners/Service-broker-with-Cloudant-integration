"""
IBM Cloudant storage backend for service broker
Provides persistent storage using IBM's managed NoSQL database
"""
import os
import uuid
import logging
from datetime import datetime
from ibm_cloud_sdk_core.authenticators import IAMAuthenticator, BasicAuthenticator
from ibm_cloud_sdk_core.api_exception import ApiException
from ibmcloudant.cloudant_v1 import CloudantV1

logger = logging.getLogger(__name__)


class CloudantStorage:
    """Cloudant-backed storage implementation for service instances and bindings"""
    
    def __init__(self, cloudant_url=None, api_key=None, username=None, password=None):
        """
        Initialize Cloudant storage
        
        Args:
            cloudant_url: Cloudant URL (e.g., https://account.cloudant.com)
            api_key: IBM Cloud API key for IAM authentication (preferred)
            username: Cloudant username (for legacy auth)
            password: Cloudant password (for legacy auth)
        """
        self.cloudant_url = cloudant_url or os.environ.get('CLOUDANT_URL')
        self.api_key = api_key or os.environ.get('CLOUDANT_API_KEY')
        self.username = username or os.environ.get('CLOUDANT_USERNAME')
        self.password = password or os.environ.get('CLOUDANT_PASSWORD')
        self.db_name = os.environ.get('CLOUDANT_DB_NAME', 'service-broker')
        
        if not self.cloudant_url:
            raise ValueError("CLOUDANT_URL environment variable is required")
        
        # Initialize Cloudant client
        self.client = self._init_client()

        # Ensure database exists
        self._ensure_database()
        
        logger.info(f"✓ Connected to Cloudant database: {self.db_name}")
    
    def _init_client(self):
        """Initialize Cloudant client with appropriate authentication (CloudantV1)"""
        if self.api_key:
            authenticator = IAMAuthenticator(self.api_key)
            client = CloudantV1(authenticator=authenticator)
            client.set_service_url(self.cloudant_url)
            return client
        elif self.username and self.password:
            authenticator = BasicAuthenticator(self.username, self.password)
            client = CloudantV1(authenticator=authenticator)
            client.set_service_url(self.cloudant_url)
            return client
        else:
            raise ValueError("Either CLOUDANT_API_KEY or CLOUDANT_USERNAME/PASSWORD is required")
    
    def _ensure_database(self):
        """Ensure the service broker database exists"""
        try:
            # Try to create database (put_database will return 201 or raise if exists)
            self.client.put_database(db=self.db_name).get_result()
            logger.info(f"✓ Database {self.db_name} exists or was created")
        except ApiException as e:
            # If database already exists, Cloudant returns 412 file_exists — ignore
            status = getattr(e, 'status_code', None) or getattr(e, 'code', None)
            if status == 412 or 'file_exists' in str(e):
                logger.info(f"Database {self.db_name} already exists (ignored)")
            else:
                logger.error(f"Error ensuring database: {e}")
                raise
        except Exception as e:
            logger.error(f"Unexpected error ensuring database: {e}")
            raise
    
    def create_instance(self, instance_id, service_id, plan_id, parameters=None, context=None):
        """Create a new service instance in Cloudant"""
        # Ensure context is a dict and preserve any request metadata
        ctx = context or {}

        document = {
            '_id': f'instance:{instance_id}',
            'type': 'instance',
            'instance_id': instance_id,
            'service_id': service_id,
            'plan_id': plan_id,
            'parameters': parameters or {},
            'context': ctx,
            'bindings': {},
            'created_at': datetime.utcnow().isoformat(),
            'updated_at': datetime.utcnow().isoformat(),
            'status': 'provisioned',
            'enabled': True,
            'active': True
        }
        
        try:
            result = self.client.post_document(db=self.db_name, document=document).get_result()
            document['_id'] = result.get('id') or document['_id']
            document['_rev'] = result.get('rev')
            return document
        except Exception as e:
            raise
    
    def get_instance(self, instance_id):
        """Get a service instance from Cloudant"""
        try:
            doc_id = f'instance:{instance_id}'
            result = self.client.get_document(db=self.db_name, doc_id=doc_id).get_result()
            return result
        except Exception as e:
            # Document not found is normal
            return None
    
    def update_instance(self, instance_id, plan_id=None, parameters=None):
        """Update a service instance in Cloudant"""
        try:
            instance = self.get_instance(instance_id)
            if not instance:
                return None
            
            if plan_id:
                instance['plan_id'] = plan_id
            
            if parameters is not None:
                instance['parameters'] = parameters
            
            instance['updated_at'] = datetime.utcnow().isoformat()
            
            # Use put_document to update by doc id
            doc_id = instance.get('_id') or f'instance:{instance_id}'
            result = self.client.put_document(db=self.db_name, doc_id=doc_id, document=instance).get_result()
            instance['_rev'] = result.get('rev')
            return instance
        except Exception as e:
            logger.error(f"Error updating instance: {e}")
            raise
    
    def delete_instance(self, instance_id):
        """Delete a service instance from Cloudant"""
        try:
            instance = self.get_instance(instance_id)
            if not instance:
                return False
            doc_id = instance.get('_id')
            rev = instance.get('_rev')
            if not doc_id or not rev:
                return False
            self.client.delete_document(db=self.db_name, doc_id=doc_id, rev=rev).get_result()
            return True
        except Exception as e:
            logger.error(f"Error deleting instance: {e}")
            return False
    
    def instance_exists(self, instance_id):
        """Check if instance exists in Cloudant"""
        return self.get_instance(instance_id) is not None
    
    def enable_instance(self, instance_id, enabled=True):
        """Enable or disable an instance"""
        try:
            instance = self.get_instance(instance_id)
            if not instance:
                return None
            
            instance['enabled'] = enabled
            instance['active'] = enabled
            instance['updated_at'] = datetime.utcnow().isoformat()
            
            self.db.put_document(instance)
            return instance
        except Exception as e:
            logger.error(f"Error enabling/disabling instance: {e}")
            raise
    
    def create_binding(self, instance_id, binding_id, plan_id, service_id, bind_resource=None, parameters=None):
        """Create a service binding in Cloudant"""
        try:
            instance = self.get_instance(instance_id)
            if not instance:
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
            
            # Store binding in instance's bindings map
            if 'bindings' not in instance:
                instance['bindings'] = {}

            instance['bindings'][binding_id] = binding
            instance['updated_at'] = datetime.utcnow().isoformat()

            # Update instance with new binding
            doc_id = instance.get('_id') or f'instance:{instance_id}'
            instance['_id'] = doc_id
            put_res = self.client.put_document(db=self.db_name, doc_id=doc_id, document=instance).get_result()
            instance['_rev'] = put_res.get('rev')

            # Also store binding as separate document for easy querying
            binding_doc = {
                '_id': f'binding:{instance_id}:{binding_id}',
                'type': 'binding',
                **binding
            }
            bind_res = self.client.post_document(db=self.db_name, document=binding_doc).get_result()
            binding_doc['_rev'] = bind_res.get('rev')

            return binding
        except Exception as e:
            logger.error(f"Error creating binding: {e}")
            raise
    
    def get_binding(self, instance_id, binding_id):
        """Get a service binding from Cloudant"""
        try:
            instance = self.get_instance(instance_id)
            if not instance or 'bindings' not in instance:
                return None
            
            return instance['bindings'].get(binding_id)
        except Exception as e:
            logger.error(f"Error getting binding: {e}")
            return None
    
    def delete_binding(self, instance_id, binding_id):
        """Delete a service binding from Cloudant"""
        try:
            instance = self.get_instance(instance_id)
            if not instance or 'bindings' not in instance:
                return False

            if binding_id in instance['bindings']:
                del instance['bindings'][binding_id]
                instance['updated_at'] = datetime.utcnow().isoformat()

                # Update instance
                doc_id = instance.get('_id') or f'instance:{instance_id}'
                instance['_id'] = doc_id
                put_res = self.client.put_document(db=self.db_name, doc_id=doc_id, document=instance).get_result()
                instance['_rev'] = put_res.get('rev')

                # Delete binding document
                try:
                    binding_doc_id = f'binding:{instance_id}:{binding_id}'
                    # Need revision to delete; fetch doc
                    binding_doc = self.client.get_document(db=self.db_name, doc_id=binding_doc_id).get_result()
                    rev = binding_doc.get('_rev')
                    self.client.delete_document(db=self.db_name, doc_id=binding_doc_id, rev=rev).get_result()
                except Exception:
                    pass  # Binding doc may not exist

                return True

            return False
        except Exception as e:
            logger.error(f"Error deleting binding: {e}")
            return False
    
    def _generate_credentials(self, instance_id, binding_id):
        """Generate credentials for a binding"""
        # Generate consistent but unique credentials
        unique_id = f"{instance_id}_{binding_id}"
        
        return {
            'uri': f'service://{unique_id}@cloudant.example.com:443/db',
            'hostname': 'cloudant.example.com',
            'port': 443,
            'username': f'user_{binding_id[:8]}',
            'password': f'pass_{binding_id[:8]}_{uuid.uuid4().hex[:8]}',
            'database': f'db_{instance_id[:8]}',
            'apikey': f'key_{uuid.uuid4().hex[:16]}'
        }
    
    def get_all_instances(self):
        """Get all service instances (for debugging/monitoring)"""
        try:
            # Query all instance documents
            result = self.client.post_find(db=self.db_name, selector={'type': 'instance'}).get_result()
            return result.get('docs', [])
        except Exception as e:
            logger.error(f"Error getting all instances: {e}")
            return []
    
    def get_instance_stats(self):
        """Get statistics about stored instances"""
        try:
            instances = self.get_all_instances()
            total_instances = len(instances)
            total_bindings = sum(len(inst.get('bindings', {})) for inst in instances)
            
            return {
                'total_instances': total_instances,
                'total_bindings': total_bindings,
                'active_instances': len([i for i in instances if i.get('active')]),
                'database_name': self.db_name
            }
        except Exception as e:
            logger.error(f"Error getting stats: {e}")
            return {}
