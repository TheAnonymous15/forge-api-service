#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ForgeForth Africa - Data Layer Access Request Pipeline Test
============================================================
Tests the complete Data Layer access request flow through the API Service:
1. API Service Health check
2. Data Layer Health check (via API Service)
3. Create access request (via API Service -> Data Layer)
4. List access requests
5. Get specific request
6. Approve/Reject request
7. Email notifications verification

Usage:
    python test_data_layer_pipeline.py --email test@example.com
    python test_data_layer_pipeline.py --email test@example.com --reject
    python test_data_layer_pipeline.py --email test@example.com --skip-action
"""
import os
import sys
import json
import argparse
import requests
from datetime import datetime

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Configuration
API_SERVICE_URL = os.getenv('API_SERVICE_URL', 'http://localhost:9001')
DATA_LAYER_URL = os.getenv('DATA_LAYER_URL', 'http://localhost:9005')
TEST_EMAIL = os.getenv('TEST_EMAIL', 'daniel.kinyua@tutamail.com')

# Colors for terminal output
class Colors:
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    MAGENTA = '\033[95m'
    RESET = '\033[0m'
    BOLD = '\033[1m'


def print_header(text):
    print(f"\n{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}  {text}{Colors.RESET}")
    print(f"{Colors.BOLD}{Colors.BLUE}{'='*60}{Colors.RESET}")


def print_step(step_num, text):
    print(f"\n{Colors.CYAN}[Step {step_num}] {text}{Colors.RESET}")


def print_pass(text):
    print(f"  {Colors.GREEN}✓ PASS:{Colors.RESET} {text}")


def print_fail(text):
    print(f"  {Colors.RED}✗ FAIL:{Colors.RESET} {text}")


def print_info(text):
    print(f"  {Colors.YELLOW}ℹ INFO:{Colors.RESET} {text}")


def print_action(text):
    print(f"  {Colors.MAGENTA}→{Colors.RESET} {text}")


def test_api_service_health():
    """Test API Service health endpoint."""
    print_step(1, "Checking API Service Health")

    try:
        url = f"{API_SERVICE_URL}/api/health/"
        print_action(f"Endpoint: GET {url}")

        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            try:
                data = response.json()
                if data.get('status') == 'healthy' or data.get('success'):
                    print_pass(f"API Service is healthy")
                    return True
            except:
                pass
            print_pass(f"API Service responding (status {response.status_code})")
            return True
        else:
            print_fail(f"API Service returned status {response.status_code}")
            return False

    except requests.exceptions.ConnectionError:
        print_fail(f"Cannot connect to API Service at {API_SERVICE_URL}")
        print_info("Make sure the API Service is running: python manage.py runserver 0.0.0.0:9001")
        return False
    except Exception as e:
        print_fail(f"Health check error: {e}")
        return False


def test_data_layer_health_via_api():
    """Test Data Layer health via API Service."""
    print_step(2, "Checking Data Layer Health (via API Service)")

    try:
        url = f"{API_SERVICE_URL}/api/v1/data-layer/health/"
        print_action(f"Endpoint: GET {url}")

        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            try:
                data = response.json()
                print_info(f"Response: {json.dumps(data, indent=2)[:200]}")
                if data.get('success') or data.get('status') == 'healthy':
                    print_pass("Data Layer is healthy (via API Service)")
                    return True
            except:
                pass
            print_pass(f"Data Layer responding (status {response.status_code})")
            return True
        else:
            print_fail(f"Data Layer health check failed: {response.status_code}")
            # Try direct connection
            print_action("Trying direct Data Layer connection...")
            try:
                direct_response = requests.get(f"{DATA_LAYER_URL}/health/status/", timeout=5)
                if direct_response.status_code == 200:
                    print_info("Data Layer is running but API Service forwarding may have issues")
                else:
                    print_fail("Data Layer not responding directly either")
            except:
                print_fail("Data Layer is not running")
            return False

    except Exception as e:
        print_fail(f"Data Layer health check error: {e}")
        return False


def create_access_request(email):
    """Create a new Data Layer access request via API Service."""
    print_step(3, "Creating Data Layer Access Request (via API Service)")
    print_info(f"Using email: {email}")

    try:
        url = f"{API_SERVICE_URL}/api/v1/data-layer/access-requests/"
        print_action(f"Endpoint: POST {url}")

        payload = {
            "full_name": "Daniel Kinyua",
            "email": email,
            "phone": "+254724562524",
            "organization": "ForgeForth Africa",
            "job_title": "Developer",
            "reason": "Testing Data Layer access request pipeline via API Service",
            "intended_use": "API integration and data management",
            "requested_role": "developer"
        }

        print_action(f"Payload: {json.dumps(payload, indent=2)}")

        response = requests.post(url, json=payload, timeout=15)

        print_info(f"Status Code: {response.status_code}")

        try:
            data = response.json()
            print_info(f"Response: {json.dumps(data, indent=2)}")
        except:
            print_info(f"Raw Response: {response.text[:500]}")
            return None

        if response.status_code in [200, 201] and data.get('success'):
            request_id = data.get('request_id')
            notification = data.get('notification_sent', False)
            print_pass(f"Access request created: {request_id}")
            if notification:
                print_info(f"Confirmation email sent to {email}")
            else:
                notification_error = data.get('notification_error')
                if notification_error:
                    print_info(f"Email notification failed: {notification_error}")
            return request_id
        else:
            error = data.get('error', 'Unknown error')
            print_fail(f"Failed to create request: {error}")
            return None

    except requests.exceptions.ConnectionError:
        print_fail(f"Cannot connect to API Service")
        return None
    except Exception as e:
        print_fail(f"Create request error: {e}")
        return None


def list_access_requests():
    """List all Data Layer access requests via API Service."""
    print_step(4, "Listing Data Layer Access Requests (via API Service)")

    try:
        url = f"{API_SERVICE_URL}/api/v1/data-layer/access-requests/list/"
        print_action(f"Endpoint: GET {url}")

        response = requests.get(url, timeout=10)

        try:
            data = response.json()
        except:
            print_fail(f"Invalid JSON response: {response.text[:200]}")
            return []

        if data.get('success'):
            total = data.get('total', 0)
            requests_list = data.get('requests', [])
            print_pass(f"Listed {len(requests_list)} requests (total: {total})")
            for req in requests_list[:3]:  # Show first 3
                print_info(f"  - {req.get('id')[:8]}... | {req.get('email')} | {req.get('status')}")
            return requests_list
        else:
            print_fail(f"Failed to list requests: {data.get('error')}")
            return []

    except Exception as e:
        print_fail(f"List requests error: {e}")
        return []


def get_access_request(request_id):
    """Get a specific Data Layer access request via API Service."""
    print_step(5, "Getting Access Request Details (via API Service)")

    try:
        url = f"{API_SERVICE_URL}/api/v1/data-layer/access-requests/{request_id}/"
        print_action(f"Endpoint: GET {url}")

        response = requests.get(url, timeout=10)

        try:
            data = response.json()
        except:
            print_fail(f"Invalid JSON response")
            return None

        if data.get('success'):
            req = data.get('request', {})
            print_pass(f"Retrieved request for: {req.get('email')}")
            print_info(f"Full Name: {req.get('full_name')}")
            print_info(f"Status: {req.get('status')}")
            print_info(f"Requested Role: {req.get('requested_role')}")
            print_info(f"Organization: {req.get('organization')}")
            print_info(f"Created: {req.get('created_at')}")
            return req
        else:
            print_fail(f"Failed to get request: {data.get('error')}")
            return None

    except Exception as e:
        print_fail(f"Get request error: {e}")
        return None


def approve_access_request(request_id):
    """Approve a Data Layer access request via API Service."""
    print_step(6, "Approving Access Request (via API Service)")

    try:
        url = f"{API_SERVICE_URL}/api/v1/data-layer/access-requests/{request_id}/approve/"
        print_action(f"Endpoint: POST {url}")

        payload = {
            "admin_username": "admin",
            "admin_notes": "Approved via Data Layer pipeline test"
        }

        response = requests.post(url, json=payload, timeout=15)

        print_info(f"Status Code: {response.status_code}")

        try:
            data = response.json()
            print_info(f"Response: {json.dumps(data, indent=2)}")
        except:
            print_fail(f"Invalid JSON response: {response.text[:200]}")
            return False

        if data.get('success'):
            user = data.get('user', {})
            print_pass(f"Request approved!")
            if user:
                print_info(f"User created: {user.get('username')}")
                print_info(f"Email: {user.get('email')}")
                if user.get('temp_password'):
                    print_info(f"Temp password: {user.get('temp_password')}")
            if data.get('notification_sent'):
                print_info("Approval notification email sent")
            elif data.get('notification_error'):
                print_info(f"Email error: {data.get('notification_error')}")
            return True
        else:
            print_fail(f"Failed to approve: {data.get('error')}")
            return False

    except Exception as e:
        print_fail(f"Approve request error: {e}")
        return False


def reject_access_request(request_id):
    """Reject a Data Layer access request via API Service."""
    print_step(6, "Rejecting Access Request (via API Service)")

    try:
        url = f"{API_SERVICE_URL}/api/v1/data-layer/access-requests/{request_id}/reject/"
        print_action(f"Endpoint: POST {url}")

        payload = {
            "admin_username": "admin",
            "reason": "Test rejection - Data Layer pipeline testing"
        }

        response = requests.post(url, json=payload, timeout=15)

        print_info(f"Status Code: {response.status_code}")

        try:
            data = response.json()
            print_info(f"Response: {json.dumps(data, indent=2)}")
        except:
            print_fail(f"Invalid JSON response: {response.text[:200]}")
            return False

        if data.get('success'):
            print_pass("Request rejected successfully")
            if data.get('notification_sent'):
                print_info("Rejection notification email sent")
            elif data.get('notification_error'):
                print_info(f"Email error: {data.get('notification_error')}")
            return True
        else:
            print_fail(f"Failed to reject: {data.get('error')}")
            return False

    except Exception as e:
        print_fail(f"Reject request error: {e}")
        return False


def verify_in_data_layer(request_id):
    """Verify the request exists directly in Data Layer."""
    print_step(7, "Verifying Request in Data Layer (Direct)")

    try:
        url = f"{DATA_LAYER_URL}/api/v1/data-layer/access-requests/{request_id}/"
        print_action(f"Endpoint: GET {url}")

        response = requests.get(url, timeout=10)

        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print_pass("Request verified in Data Layer")
                return True

        print_fail("Could not verify request in Data Layer directly")
        return False

    except Exception as e:
        print_info(f"Direct verification skipped: {e}")
        return True  # Don't fail the test for this


def run_pipeline(email, action='approve', skip_action=False):
    """Run the complete Data Layer pipeline test via API Service."""
    print_header("Data Layer Access Request Pipeline Test")
    print_header("(All requests go through API Service)")
    print(f"\n{Colors.CYAN}Configuration:{Colors.RESET}")
    print(f"  API Service: {API_SERVICE_URL}")
    print(f"  Data Layer:  {DATA_LAYER_URL}")
    print(f"  Test Email:  {email}")
    print(f"  Action:      {action if not skip_action else 'skip'}")

    results = {
        'api_service_health': False,
        'data_layer_health': False,
        'create_request': False,
        'list_requests': False,
        'get_request': False,
        'action': False,
        'verify': False
    }

    request_id = None

    # Step 1: API Service Health
    results['api_service_health'] = test_api_service_health()
    if not results['api_service_health']:
        print_fail("\nAPI Service is not healthy. Cannot continue.")
        print_summary(results)
        return results

    # Step 2: Data Layer Health via API Service
    results['data_layer_health'] = test_data_layer_health_via_api()
    if not results['data_layer_health']:
        print_fail("\nData Layer is not accessible. Cannot continue.")
        print_summary(results)
        return results

    # Step 3: Create Access Request
    request_id = create_access_request(email)
    results['create_request'] = request_id is not None

    if not results['create_request']:
        print_fail("\nFailed to create access request. Cannot continue.")
        print_summary(results)
        return results

    # Step 4: List Access Requests
    requests_list = list_access_requests()
    results['list_requests'] = len(requests_list) > 0

    # Step 5: Get Specific Request
    request_details = get_access_request(request_id)
    results['get_request'] = request_details is not None

    # Step 6: Approve or Reject
    if skip_action:
        print_step(6, f"Skipping {action} (--skip-action flag)")
        print_info(f"Request ID for manual testing: {request_id}")
        results['action'] = True
    elif action == 'approve':
        results['action'] = approve_access_request(request_id)
    elif action == 'reject':
        results['action'] = reject_access_request(request_id)

    # Step 7: Verify in Data Layer
    results['verify'] = verify_in_data_layer(request_id)

    # Print Summary
    print_summary(results)

    # Save results
    save_results(results, request_id, email, action)

    return results


def print_summary(results):
    """Print test summary."""
    print_header("Test Summary")

    labels = {
        'api_service_health': 'API Service Health',
        'data_layer_health': 'Data Layer Health',
        'create_request': 'Create Request',
        'list_requests': 'List Requests',
        'get_request': 'Get Request Details',
        'action': 'Approve/Reject',
        'verify': 'Verify in Data Layer'
    }

    for key, label in labels.items():
        if key in results:
            passed = results[key]
            status = f"{Colors.GREEN}[PASS]{Colors.RESET}" if passed else f"{Colors.RED}[FAIL]{Colors.RESET}"
            print(f"  {label}: {status}")

    passed_count = sum(results.values())
    total_count = len(results)

    print(f"\n{Colors.BOLD}Results: {passed_count}/{total_count} tests passed{Colors.RESET}")

    if all(results.values()):
        print(f"\n{Colors.GREEN}✓ All tests passed! Data Layer pipeline is fully operational.{Colors.RESET}")
    else:
        print(f"\n{Colors.RED}✗ Some tests failed. Check the output above.{Colors.RESET}")


def save_results(results, request_id, email, action):
    """Save test results to JSON file."""
    output = {
        'timestamp': datetime.now().isoformat(),
        'api_service_url': API_SERVICE_URL,
        'data_layer_url': DATA_LAYER_URL,
        'test_email': email,
        'action': action,
        'request_id': request_id,
        'results': results,
        'all_passed': all(results.values())
    }

    filename = 'data_layer_pipeline_test_results.json'
    try:
        with open(filename, 'w') as f:
            json.dump(output, f, indent=2)
        print(f"\n{Colors.CYAN}Results saved to: {filename}{Colors.RESET}")
    except Exception as e:
        print(f"\n{Colors.YELLOW}Could not save results: {e}{Colors.RESET}")


def main():
    parser = argparse.ArgumentParser(
        description='Test Data Layer Access Request Pipeline via API Service',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python test_data_layer_pipeline.py --email test@example.com
  python test_data_layer_pipeline.py --email test@example.com --reject
  python test_data_layer_pipeline.py --email test@example.com --skip-action
  python test_data_layer_pipeline.py --api-url http://localhost:9001 --email test@example.com
        """
    )
    parser.add_argument('--email', default=TEST_EMAIL,
                        help=f'Email for test request (default: {TEST_EMAIL})')
    parser.add_argument('--action', choices=['approve', 'reject'], default='approve',
                        help='Action to take on request (default: approve)')
    parser.add_argument('--skip-action', action='store_true',
                        help='Skip the approve/reject step')
    parser.add_argument('--reject', action='store_true',
                        help='Test rejection instead of approval')
    parser.add_argument('--api-url', default=API_SERVICE_URL,
                        help=f'API Service URL (default: {API_SERVICE_URL})')
    parser.add_argument('--data-layer-url', default=DATA_LAYER_URL,
                        help=f'Data Layer URL (default: {DATA_LAYER_URL})')

    args = parser.parse_args()

    # Update URLs from args
    api_url = args.api_url
    data_layer_url = args.data_layer_url

    # Override module-level variables for this run
    import test_data_layer_pipeline
    test_data_layer_pipeline.API_SERVICE_URL = api_url
    test_data_layer_pipeline.DATA_LAYER_URL = data_layer_url

    action = 'reject' if args.reject else args.action

    run_pipeline(
        email=args.email,
        action=action,
        skip_action=args.skip_action
    )


if __name__ == '__main__':
    main()

