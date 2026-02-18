"""
OSB API routes for the Service Broker
"""
import logging
from flask import Blueprint, request, jsonify, current_app
from app.auth import require_auth, check_api_version, get_originating_identity
from app.catalog import get_catalog, validate_service_and_plan
from app.errors import (
    AsyncRequiredError, ConflictError, UnprocessableEntityError, 
    NotFoundError, GoneError, BadRequestError
)

logger = logging.getLogger(__name__)

api_bp = Blueprint('api', __name__, url_prefix='/v2')


# ============================================================================
# Catalog Endpoints
# ============================================================================

@api_bp.route('/catalog', methods=['GET'])
@require_auth
@check_api_version
def get_service_catalog():
    """
    GET /v2/catalog
    Returns the service catalog
    """
    logger.info('Fetching service catalog')
    catalog = get_catalog()
    return jsonify(catalog), 200


# ============================================================================
# Service Instance Endpoints
# ============================================================================

@api_bp.route('/service_instances/<instance_id>', methods=['PUT'])
@require_auth
@check_api_version
def provision_service_instance(instance_id):
    """
    PUT /v2/service_instances/:instance_id
    Provisions a new service instance
    """
    logger.info(f'Provisioning service instance: {instance_id}')
    
    storage = current_app.storage
    data = request.get_json() or {}
    
    # Validate required fields
    service_id = data.get('service_id')
    plan_id = data.get('plan_id')
    
    if not service_id or not plan_id:
        raise BadRequestError('Missing required fields: service_id, plan_id')
    
    # Validate service and plan exist in catalog
    valid, service, plan = validate_service_and_plan(service_id, plan_id)
    if not valid:
        raise UnprocessableEntityError('Invalid service_id or plan_id')
    
    # Check if instance already exists
    existing = storage.get_instance(instance_id)
    if existing:
        if existing['service_id'] == service_id and existing['plan_id'] == plan_id:
            # Idempotent - return existing instance
            logger.info(f'Instance {instance_id} already exists')
            return jsonify({
                'dashboard_url': f'http://localhost:8080/instances/{instance_id}',
                'instance_id': existing.get('_id', instance_id)
            }), 200
        else:
            # Conflict - different service/plan combination
            raise ConflictError('Instance already exists with different service/plan')
    
    # Get context and parameters
    context = data.get('context', {})
    # Capture request source metadata for auditing/tracing
    try:
        originating = get_originating_identity()
    except Exception:
        originating = None

    request_meta = {
        'remote_addr': request.remote_addr,
        'x_forwarded_for': request.headers.get('X-Forwarded-For'),
        'host': request.headers.get('Host'),
        'origin_header': request.headers.get('Origin'),
        'referer': request.referrer,
        'originating_identity': originating
    }

    # Merge/annotate context with request metadata under a reserved key
    context = {**context, '_request_meta': request_meta}
    parameters = data.get('parameters', {})
    
    # Create the instance
    instance = storage.create_instance(
        instance_id,
        service_id,
        plan_id,
        parameters,
        context
    )
    
    logger.info(f'Service instance {instance_id} provisioned successfully')
    
    # Return 201 Created
    return jsonify({
        'dashboard_url': f'http://localhost:8080/instances/{instance_id}',
        'instance_id': instance.get('_id', instance_id)
    }), 201


@api_bp.route('/service_instances/<instance_id>', methods=['PATCH'])
@require_auth
@check_api_version
def update_service_instance(instance_id):
    """
    PATCH /v2/service_instances/:instance_id
    Updates a service instance
    """
    logger.info(f'Updating service instance: {instance_id}')
    
    storage = current_app.storage
    data = request.get_json() or {}
    
    # Validate required fields
    service_id = data.get('service_id')
    if not service_id:
        raise BadRequestError('Missing required field: service_id')
    
    # Check instance exists
    instance = storage.get_instance(instance_id)
    if not instance:
        raise NotFoundError(f'Service instance {instance_id} not found')
    
    # Get optional parameters
    plan_id = data.get('plan_id')
    parameters = data.get('parameters')
    
    # Validate if plan is being changed
    if plan_id and plan_id != instance['plan_id']:
        valid, service, plan = validate_service_and_plan(service_id, plan_id)
        if not valid:
            raise UnprocessableEntityError('Invalid plan_id')
        
        if not current_app.config['PLAN_UPDATEABLE']:
            raise UnprocessableEntityError('Plan updates are not supported for this service')
    
    # Update the instance
    updated = storage.update_instance(instance_id, plan_id, parameters)
    
    logger.info(f'Service instance {instance_id} updated successfully')
    
    return jsonify({}), 200


@api_bp.route('/service_instances/<instance_id>', methods=['DELETE'])
@require_auth
@check_api_version
def deprovision_service_instance(instance_id):
    """
    DELETE /v2/service_instances/:instance_id
    Deprovisions a service instance
    """
    logger.info(f'Deprovisioning service instance: {instance_id}')
    
    storage = current_app.storage
    # Get query parameters
    service_id = request.args.get('service_id')
    plan_id = request.args.get('plan_id')
    
    if not service_id or not plan_id:
        raise BadRequestError('Missing required query parameters: service_id, plan_id')
    
    # Check instance exists
    instance = storage.get_instance(instance_id)
    if not instance:
        # Already gone - return 410
        logger.info(f'Instance {instance_id} does not exist')
        return jsonify({}), 410
    
    # Delete the instance
    storage.delete_instance(instance_id)
    
    logger.info(f'Service instance {instance_id} deprovisioned successfully')
    
    return jsonify({}), 200


@api_bp.route('/service_instances/<instance_id>/last_operation', methods=['GET'])
@require_auth
@check_api_version
def get_instance_last_operation(instance_id):
    """
    GET /v2/service_instances/:instance_id/last_operation
    Gets the status of the last operation for a service instance
    """
    logger.info(f'Fetching last operation for instance: {instance_id}')
    
    storage = current_app.storage
    # Check instance exists
    instance = storage.get_instance(instance_id)
    if not instance:
        raise GoneError(f'Service instance {instance_id} not found')
    
    # For now, return succeeded immediately (synchronous operations)
    return jsonify({
        'state': 'succeeded',
        'description': 'Service instance operation completed successfully'
    }), 200


# ============================================================================
# Service Binding Endpoints
# ============================================================================

@api_bp.route('/service_instances/<instance_id>/service_bindings/<binding_id>', methods=['PUT'])
@require_auth
@check_api_version
def create_service_binding(instance_id, binding_id):
    """
    PUT /v2/service_instances/:instance_id/service_bindings/:binding_id
    Creates a service binding
    """
    logger.info(f'Creating service binding: {binding_id} for instance: {instance_id}')
    
    storage = current_app.storage
    data = request.get_json() or {}
    
    # Validate required fields
    service_id = data.get('service_id')
    plan_id = data.get('plan_id')
    
    if not service_id or not plan_id:
        raise BadRequestError('Missing required fields: service_id, plan_id')
    
    # Check instance exists
    instance = storage.get_instance(instance_id)
    if not instance:
        raise NotFoundError(f'Service instance {instance_id} not found')
    
    # Check if binding already exists
    existing_binding = storage.get_binding(instance_id, binding_id)
    if existing_binding:
        logger.info(f'Binding {binding_id} already exists')
        return jsonify({
            'credentials': existing_binding['credentials']
        }), 200
    
    # Get optional parameters
    bind_resource = data.get('bind_resource', {})
    parameters = data.get('parameters', {})
    
    # Create the binding
    binding = storage.create_binding(
        instance_id,
        binding_id,
        plan_id,
        service_id,
        bind_resource,
        parameters
    )
    
    logger.info(f'Service binding {binding_id} created successfully')
    
    return jsonify({
        'credentials': binding['credentials']
    }), 201


@api_bp.route('/service_instances/<instance_id>/service_bindings/<binding_id>', methods=['DELETE'])
@require_auth
@check_api_version
def delete_service_binding(instance_id, binding_id):
    """
    DELETE /v2/service_instances/:instance_id/service_bindings/:binding_id
    Deletes a service binding
    """
    logger.info(f'Deleting service binding: {binding_id} from instance: {instance_id}')
    
    storage = current_app.storage
    # Get query parameters
    service_id = request.args.get('service_id')
    plan_id = request.args.get('plan_id')
    
    if not service_id or not plan_id:
        raise BadRequestError('Missing required query parameters: service_id, plan_id')
    
    # Check if binding exists
    binding = storage.get_binding(instance_id, binding_id)
    if not binding:
        # Already gone - return 410
        logger.info(f'Binding {binding_id} does not exist')
        return jsonify({}), 410
    
    # Delete the binding
    storage.delete_binding(instance_id, binding_id)
    
    logger.info(f'Service binding {binding_id} deleted successfully')
    
    return jsonify({}), 200


# ============================================================================
# IBM Cloud Extension Endpoints - Enable/Disable Service Instances
# ============================================================================

@api_bp.route('/bluemix_v1/service_instances/<instance_id>', methods=['GET'])
@require_auth
@check_api_version
def get_service_instance_state(instance_id):
    """
    GET /bluemix_v1/service_instances/:instance_id
    Gets the current state of a service instance
    """
    logger.info(f'Fetching state of service instance: {instance_id}')
    
    storage = current_app.storage
    # Check instance exists
    instance = storage.get_instance(instance_id)
    if not instance:
        raise GoneError(f'Service instance {instance_id} not found')
    
    return jsonify({
        'enabled': instance['enabled'],
        'active': instance['active'],
        'last_active': None
    }), 200


@api_bp.route('/bluemix_v1/service_instances/<instance_id>', methods=['PUT'])
@require_auth
@check_api_version
def update_service_instance_state(instance_id):
    """
    PUT /bluemix_v1/service_instances/:instance_id
    Updates the state (enable/disable) of a service instance
    """
    logger.info(f'Updating state of service instance: {instance_id}')
    
    storage = current_app.storage
    data = request.get_json() or {}
    enabled = data.get('enabled')
    
    if enabled is None:
        raise BadRequestError('Missing required field: enabled')
    
    # Check instance exists
    instance = storage.get_instance(instance_id)
    if not instance:
        raise GoneError(f'Service instance {instance_id} not found')
    
    # Update the instance state
    updated = storage.enable_instance(instance_id, enabled)
    
    logger.info(f'Service instance {instance_id} state updated to enabled={enabled}')
    
    return jsonify({
        'enabled': updated['enabled'],
        'active': updated['active'],
        'last_active': None
    }), 200
