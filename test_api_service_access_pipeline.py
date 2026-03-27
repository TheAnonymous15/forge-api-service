#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ForgeForth Africa - API Service Access Request Pipeline Test
============================================================
Tests the full pipeline:
1. API Service receives request
2. Forwards to Data Layer
3. Data Layer processes and stores
4. Data Layer sends confirmation email
5. Response flows back to API Service
"""
import os
import sys
import json
import time
import requests
from datetime import datetime

# Configuration
API_SERVICE_URL = os.getenv('API_SERVICE_URL', 'http://localhost:9001')
DATA_LAYER_URL = os.getenv('DATA_LAYER_URL', 'http://localhost:9005')

# Colors for terminal output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    BOLD = '\033[1m'
    END = '\033[0m'


def print_header(text):
    print(f"\n{Colors.BOLD}{Colors.CYAN}{'='*60}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.CYAN}  {text}{Colors.END}")
    print(f"{Colors.BOLD}{Colors.CYAN}{'='*60}{Colors.END}")


def print_step(step_num, text):
    print(f"\n{Colors.BLUE}[Step {step_num}]{Colors.END} {Colors.BOLD}{text}{Colors.END}")


def print_success(text):
    print(f"  {Colors.GREEN}✓ PASS:{Colors.END} {text}")


def print_fail(text):
    print(f"  {Colors.RED}✗ FAIL:{Colors.END} {text}")


def print_info(text):
    print(f"  {Colors.YELLOW}ℹ INFO:{Colors.END} {text}")


def print_arrow(text):
    print(f"  {Colors.CYAN}→{Colors.END} {text}")


def test_service_health(url, name):
    """Test if a service is healthy."""
    try:
        # Different health endpoints for different services
        if 'api_service' in name.lower() or name == 'API Service':
            health_url = f"{url}/api/health/"
        else:
            # Data Layer uses /api/v1/data-layer/health/
            health_url = f"{url}/api/v1/data-layer/health/"

        response = requests.get(health_url, timeout=10)
        if response.status_code == 200:
            try:
                data = response.json()
                if data.get('success') or data.get('status') == 'healthy':
                    print_success(f"{name} is healthy at {health_url}")
                    return True
            except:
                # Even if no JSON, 200 means healthy
                print_success(f"{name} is healthy (status 200)")
                return True
        print_fail(f"{name} returned status {response.status_code}")
        return False
    except requests.exceptions.ConnectionError:
        print_fail(f"{name} is not reachable at {url}")
        return False
    except Exception as e:
        print_fail(f"{name} health check failed: {e}")
        return False


def test_create_access_request_via_api_service(email):
    """Test creating an access request via API Service."""
    url = f"{API_SERVICE_URL}/api/v1/api-service/access-requests/"

    data = {
        'full_name': 'Pipeline Test User',
        'email': email,
        'phone': '+27123456789',
        'organization': 'Test Organization',
        'job_title': 'Test Engineer',
        'requested_role': 'developer',
        'reason': 'Testing the API Service access request pipeline',
        'intended_use': 'Development and testing purposes'
    }

    print_arrow(f"Creating access request for: {email}")
    print_arrow(f"Endpoint: POST {url}")

    try:
        response = requests.post(url, json=data, timeout=30)
        result = response.json()

        print_info(f"Status Code: {response.status_code}")
        print_info(f"Response: {json.dumps(result, indent=2)[:500]}")

        if response.status_code in [200, 201] and result.get('success'):
            request_id = result.get('request_id')
            print_success(f"Access request created: {request_id}")
            return request_id, result
        else:
            print_fail(f"Failed to create request: {result.get('error', 'Unknown error')}")
            return None, result

    except requests.exceptions.ConnectionError:
        print_fail(f"API Service not reachable at {API_SERVICE_URL}")
        return None, None
    except Exception as e:
        print_fail(f"Request failed: {e}")
        return None, None


def test_list_access_requests_via_api_service():
    """Test listing access requests via API Service."""
    url = f"{API_SERVICE_URL}/api/v1/api-service/access-requests/list/"

    print_arrow(f"Listing access requests")
    print_arrow(f"Endpoint: GET {url}")

    try:
        response = requests.get(url, timeout=30)
        result = response.json()

        if response.status_code == 200 and result.get('success'):
            total = result.get('total', 0)
            requests_list = result.get('requests', [])
            print_success(f"Listed {len(requests_list)} requests (total: {total})")
            return requests_list
        else:
            print_fail(f"Failed to list requests: {result.get('error', 'Unknown error')}")
            return []

    except Exception as e:
        print_fail(f"Request failed: {e}")
        return []


def test_get_access_request_via_api_service(request_id):
    """Test getting a specific access request via API Service."""
    url = f"{API_SERVICE_URL}/api/v1/api-service/access-requests/{request_id}/"

    print_arrow(f"Getting access request: {request_id}")
    print_arrow(f"Endpoint: GET {url}")

    try:
        response = requests.get(url, timeout=30)
        result = response.json()

        if response.status_code == 200 and result.get('success'):
            req = result.get('request', {})
            print_success(f"Retrieved request for: {req.get('email')}")
            print_info(f"Status: {req.get('status')}")
            print_info(f"Requested Role: {req.get('requested_role')}")
            return req
        else:
            print_fail(f"Failed to get request: {result.get('error', 'Unknown error')}")
            return None

    except Exception as e:
        print_fail(f"Request failed: {e}")
        return None


def test_approve_access_request_via_api_service(request_id):
    """Test approving an access request via API Service."""
    url = f"{API_SERVICE_URL}/api/v1/api-service/access-requests/{request_id}/approve/"

    data = {
        'admin_username': 'pipeline_test_admin',
        'admin_notes': 'Approved via pipeline test'
    }

    print_arrow(f"Approving access request: {request_id}")
    print_arrow(f"Endpoint: POST {url}")

    try:
        response = requests.post(url, json=data, timeout=30)
        result = response.json()

        print_info(f"Status Code: {response.status_code}")

        if response.status_code == 200 and result.get('success'):
            user = result.get('user', {})
            print_success(f"Request approved!")
            print_info(f"Created username: {user.get('username')}")
            print_info(f"Temp password: {user.get('temp_password', '***')}")
            print_info(f"Notification sent: {result.get('notification_sent')}")
            return result
        else:
            print_fail(f"Failed to approve: {result.get('error', 'Unknown error')}")
            return None

    except Exception as e:
        print_fail(f"Request failed: {e}")
        return None


def test_reject_access_request_via_api_service(request_id):
    """Test rejecting an access request via API Service."""
    url = f"{API_SERVICE_URL}/api/v1/api-service/access-requests/{request_id}/reject/"

    data = {
        'admin_username': 'pipeline_test_admin',
        'reason': 'Rejected via pipeline test'
    }

    print_arrow(f"Rejecting access request: {request_id}")
    print_arrow(f"Endpoint: POST {url}")

    try:
        response = requests.post(url, json=data, timeout=30)
        result = response.json()

        if response.status_code == 200 and result.get('success'):
            print_success(f"Request rejected!")
            print_info(f"Notification sent: {result.get('notification_sent')}")
            return result
        else:
            print_fail(f"Failed to reject: {result.get('error', 'Unknown error')}")
            return None

    except Exception as e:
        print_fail(f"Request failed: {e}")
        return None


def verify_in_data_layer(request_id):
    """Verify the request exists in Data Layer directly."""
    url = f"{DATA_LAYER_URL}/api/v1/api-service/access-requests/{request_id}/"

    print_arrow(f"Verifying in Data Layer directly")
    print_arrow(f"Endpoint: GET {url}")

    try:
        response = requests.get(url, timeout=30)
        result = response.json()

        if response.status_code == 200 and result.get('success'):
            print_success(f"Request verified in Data Layer")
            return True
        else:
            print_fail(f"Request not found in Data Layer")
            return False

    except Exception as e:
        print_fail(f"Data Layer verification failed: {e}")
        return False


def run_pipeline_test(custom_email=None, skip_approval=False):
    """Run the full pipeline test."""
    print_header("API Service Access Request Pipeline Test")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"API Service: {API_SERVICE_URL}")
    print(f"Data Layer: {DATA_LAYER_URL}")

    results = {
        'api_service_health': False,
        'data_layer_health': False,
        'create_request': False,
        'list_requests': False,
        'get_request': False,
        'verify_data_layer': False,
    }

    # Only include approval test if not skipped
    if not skip_approval:
        results['approve_request'] = False

    # Step 1: Check API Service health
    print_step(1, "Checking API Service Health")
    results['api_service_health'] = test_service_health(API_SERVICE_URL, "API Service")

    if not results['api_service_health']:
        print_fail("API Service is not healthy. Cannot continue.")
        return results

    # Step 2: Check Data Layer health
    print_step(2, "Checking Data Layer Health")
    results['data_layer_health'] = test_service_health(DATA_LAYER_URL, "Data Layer")

    if not results['data_layer_health']:
        print_fail("Data Layer is not healthy. Cannot continue.")
        return results

    # Step 3: Create access request via API Service
    print_step(3, "Creating Access Request via API Service")
    test_email = custom_email or f"test_{int(time.time())}@pipeline.test"
    print_info(f"Using email: {test_email}")

    request_id, create_result = test_create_access_request_via_api_service(test_email)

    if request_id:
        results['create_request'] = True
    else:
        print_fail("Failed to create access request. Cannot continue.")
        return results

    # Step 4: List access requests
    print_step(4, "Listing Access Requests via API Service")
    requests_list = test_list_access_requests_via_api_service()
    if requests_list is not None:
        results['list_requests'] = True

    # Step 5: Get specific request
    print_step(5, "Getting Access Request Details via API Service")
    request_details = test_get_access_request_via_api_service(request_id)
    if request_details:
        results['get_request'] = True

    # Step 6: Verify in Data Layer directly
    print_step(6, "Verifying Request in Data Layer")
    results['verify_data_layer'] = verify_in_data_layer(request_id)

    # Step 7: Approve the request (only if not skipped)
    if not skip_approval:
        print_step(7, "Approving Access Request via API Service")
        approve_result = test_approve_access_request_via_api_service(request_id)
        if approve_result:
            results['approve_request'] = True
    else:
        print_step(7, "Skipping Approval (--skip-approval flag)")
        print_info("Approval step skipped as requested")

    # Summary
    print_header("Test Summary")

    passed = sum(1 for v in results.values() if v)
    total = len(results)

    for test_name, passed_test in results.items():
        status = f"{Colors.GREEN}[PASS]{Colors.END}" if passed_test else f"{Colors.RED}[FAIL]{Colors.END}"
        print(f"  {test_name.replace('_', ' ').title()}: {status}")

    print(f"\n{Colors.BOLD}Results: {passed}/{total} tests passed{Colors.END}")

    if passed == total:
        print(f"{Colors.GREEN}✓ All tests passed! Pipeline is fully operational.{Colors.END}")
    else:
        print(f"{Colors.RED}✗ Some tests failed. Check the output above.{Colors.END}")

    return results


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='Test API Service Access Request Pipeline')
    parser.add_argument('--email', '-e', type=str, default='daniel.kinyua@tutamail.com',
                        help='Email address to use for test (default: daniel.kinyua@tutamail.com)')
    parser.add_argument('--skip-approval', '-s', action='store_true',
                        help='Skip the approval step')

    args = parser.parse_args()

    print(f"Test email: {args.email}")
    print(f"Skip approval: {args.skip_approval}")

    results = run_pipeline_test(custom_email=args.email, skip_approval=args.skip_approval)

    # Exit with appropriate code
    if all(results.values()):
        sys.exit(0)
    else:
        sys.exit(1)

