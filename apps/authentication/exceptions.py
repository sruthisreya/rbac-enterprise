"""
Centralised exception handler for all API responses.
Ensures every error follows the same JSON envelope.
"""
from rest_framework.views import exception_handler
from rest_framework.response import Response
from rest_framework import status


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is not None:
        error_data = {
            'success': False,
            'message': _extract_message(response.data),
            'errors': response.data if not isinstance(response.data, str) else None,
            'status_code': response.status_code,
        }
        return Response(error_data, status=response.status_code)

    return response


def _extract_message(data):
    if isinstance(data, str):
        return data
    if isinstance(data, dict):
        # Try common keys
        for key in ('detail', 'message', 'non_field_errors'):
            if key in data:
                v = data[key]
                return str(v[0]) if isinstance(v, list) else str(v)
        # Fall back to first value
        first = next(iter(data.values()), None)
        if isinstance(first, list):
            return str(first[0])
        return str(first) if first else 'An error occurred.'
    if isinstance(data, list) and data:
        return str(data[0])
    return 'An error occurred.'
