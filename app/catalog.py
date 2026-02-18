"""
Service catalog definition for the Service Broker
"""
import uuid
from flask import current_app


def get_catalog():
    """Get the service broker catalog"""
    return {
        'services': [
            {
                'name': current_app.config['SERVICE_NAME'],
                'id': current_app.config['SERVICE_ID'],
                'description': current_app.config['SERVICE_DESCRIPTION'],
                'bindable': current_app.config['SUPPORT_BINDING'],
                'tags': ['lightweight', 'example'],
                'metadata': {
                    'displayName': 'Example Service',
                    'imageUrl': 'https://example.com/icon.png',
                    'longDescription': 'A sample service broker for IBM Cloud',
                    'providerDisplayName': 'Example Provider',
                    'documentationUrl': 'https://example.com/docs',
                    'supportUrl': 'https://example.com/support'
                },
                'plan_updateable': current_app.config['PLAN_UPDATEABLE'],
                'plans': [
                    {
                        'name': current_app.config['PLAN_NAME'],
                        'id': current_app.config['PLAN_ID'],
                        'description': current_app.config['PLAN_DESCRIPTION'],
                        'free': True,
                        'metadata': {
                            'displayName': 'Standard',
                            'bullets': [
                                'Sample service instance',
                                'Development grade',
                                'Limited resources'
                            ],
                            'costs': [
                                {
                                    'amount': {
                                        'usd': 0.0
                                    },
                                    'unit': 'MONTHLY'
                                }
                            ]
                        }
                    }
                ],
                'requires': []
            }
        ]
    }


def validate_service_and_plan(service_id, plan_id):
    """Validate that the service and plan exist in the catalog"""
    catalog = get_catalog()
    
    for service in catalog['services']:
        if service['id'] == service_id:
            for plan in service['plans']:
                if plan['id'] == plan_id:
                    return True, service, plan
            return False, None, None
    
    return False, None, None
