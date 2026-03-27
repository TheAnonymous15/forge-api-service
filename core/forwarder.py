# -*- coding: utf-8 -*-
"""
API Service - Request Forwarder Utility
========================================
Forwards all requests from API Service to Data Layer.
API Service is stateless and does not store any data.
"""
import logging
import requests
from django.conf import settings
from rest_framework.response import Response

logger = logging.getLogger('api_service.forwarder')

# Data Layer URL
DATA_LAYER_URL = getattr(settings, 'DATA_LAYER_URL', 'http://localhost:9005')


def forward_request(request, endpoint_path, timeout=30):
    """
    Forward a request to the Data Layer.

    Args:
        request: Django request object
        endpoint_path: Data Layer endpoint path (e.g., '/api/v1/users/')
        timeout: Request timeout in seconds

    Returns:
        Response object with Data Layer data
    """
    # Build full URL
    url = f"{DATA_LAYER_URL}{endpoint_path}"

    # Get HTTP method
    method = request.method

    # Prepare headers
    headers = {
        'Content-Type': 'application/json',
    }

    # Forward authorization if present
    if 'Authorization' in request.headers:
        headers['Authorization'] = request.headers['Authorization']

    # Forward other important headers
    for header in ['User-Agent', 'X-Forwarded-For', 'X-Real-IP']:
        if header in request.headers:
            headers[header] = request.headers[header]

    logger.info(f"Forwarding {method} {endpoint_path} to Data Layer")

    try:
        # Forward request based on method
        if method == 'GET':
            response = requests.get(
                url,
                params=request.query_params.dict() if hasattr(request, 'query_params') else {},
                headers=headers,
                timeout=timeout
            )
        elif method == 'POST':
            response = requests.post(
                url,
                json=request.data if hasattr(request, 'data') else {},
                headers=headers,
                timeout=timeout
            )
        elif method == 'PUT':
            response = requests.put(
                url,
                json=request.data if hasattr(request, 'data') else {},
                headers=headers,
                timeout=timeout
            )
        elif method == 'PATCH':
            response = requests.patch(
                url,
                json=request.data if hasattr(request, 'data') else {},
                headers=headers,
                timeout=timeout
            )
        elif method == 'DELETE':
            response = requests.delete(
                url,
                headers=headers,
                timeout=timeout
            )
        else:
            logger.warning(f"Unsupported HTTP method: {method}")
            return Response(
                {'error': f'Unsupported method: {method}'},
                status=405
            )

        # Parse response
        try:
            data = response.json()
        except Exception:
            data = {'detail': response.text if response.text else 'No content'}

        logger.info(f"Data Layer response: {response.status_code} ({len(str(data))} bytes)")

        # Return Data Layer response with same status code
        return Response(data, status=response.status_code)

    except requests.exceptions.Timeout:
        logger.error(f"Data Layer request timeout for {endpoint_path}")
        return Response(
            {'error': 'Data Layer request timeout'},
            status=504
        )
    except requests.exceptions.ConnectionError:
        logger.error(f"Cannot connect to Data Layer at {DATA_LAYER_URL}")
        return Response(
            {'error': 'Data Layer unavailable', 'data_layer_url': DATA_LAYER_URL},
            status=503
        )
    except Exception as e:
        logger.error(f"Forwarding error for {endpoint_path}: {str(e)}")
        return Response(
            {'error': f'Request forwarding failed: {str(e)}'},
            status=500
        )


def forward_to_data_layer(endpoint_path, timeout=30):
    """
    Decorator to forward requests to Data Layer.

    Usage:
        @api_view(['GET', 'POST'])
        @forward_to_data_layer('/api/v1/users/')
        def user_list(request):
            pass  # This function body is not used
    """
    def decorator(view_func):
        def wrapper(request, *args, **kwargs):
            # Build endpoint path with URL parameters
            path = endpoint_path
            for key, value in kwargs.items():
                path = path.replace(f'{{{key}}}', str(value))

            return forward_request(request, path, timeout)
        return wrapper
    return decorator

