"""
Flask application factory for IBM Open Service Broker
"""
import logging
from flask import Flask, jsonify
from app.config import Config
from app.auth import require_auth
from app.errors import BrokerException
from app.storage_factory import get_storage

logger = logging.getLogger(__name__)


def create_app():
    """Create and configure the Flask application"""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Initialize storage backend (in-memory or Cloudant)
    app.storage = get_storage()
    
    # Register error handlers
    @app.errorhandler(BrokerException)
    def handle_broker_exception(error):
        response = jsonify({'description': str(error.description)})
        response.status_code = error.status_code
        return response
    
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({'description': 'Bad request'}), 400
    
    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({'description': 'Unauthorized'}), 401
    
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'description': 'Not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'description': 'Internal server error'}), 500
    
    # Health check endpoint (no auth required)
    @app.route('/health', methods=['GET'])
    def health():
        """Health check endpoint for container orchestration"""
        return jsonify({'status': 'healthy'}), 200
    
    # Ready check endpoint (no auth required)
    @app.route('/ready', methods=['GET'])
    def ready():
        """Readiness check endpoint"""
        return jsonify({'status': 'ready'}), 200
    
    # Public instance details endpoint (dashboard access - no auth required)
    @app.route('/instances/<instance_id>', methods=['GET'])
    def get_instance_details(instance_id):
        """Public endpoint to retrieve instance details with unique ID"""
        logger.info(f'Fetching instance details: {instance_id}')
        instance = app.storage.get_instance(instance_id)
        
        if not instance:
            return jsonify({'description': f'Service instance {instance_id} not found'}), 404
        
        return jsonify({
            'instance_id': instance_id,
            'unique_id': instance.get('_id'),
            'service_id': instance.get('service_id'),
            'plan_id': instance.get('plan_id'),
            'status': instance.get('status'),
            'created_at': instance.get('created_at'),
            'updated_at': instance.get('updated_at'),
            'bindings_count': len(instance.get('bindings', {}))
        }), 200
    
    # Register blueprints
    from app.routes import api_bp
    app.register_blueprint(api_bp)
    
    return app
