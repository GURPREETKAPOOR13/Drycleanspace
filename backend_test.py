#!/usr/bin/env python3

import requests
import sys
import json
from datetime import datetime

class DrycleanspaceAPITester:
    def __init__(self, base_url="https://premium-shine-8.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []

    def run_test(self, name, method, endpoint, expected_status, data=None, headers=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        if headers is None:
            headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"   Response: {json.dumps(response_data, indent=2)[:200]}...")
                except:
                    print(f"   Response: {response.text[:200]}...")
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text[:200]}...")
                self.failed_tests.append({
                    'test': name,
                    'expected': expected_status,
                    'actual': response.status_code,
                    'response': response.text[:200]
                })

            return success, response.json() if success and response.content else {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            self.failed_tests.append({
                'test': name,
                'error': str(e)
            })
            return False, {}

    def test_api_root(self):
        """Test API root endpoint"""
        return self.run_test(
            "API Root",
            "GET",
            "api/",
            200
        )

    def test_get_services(self):
        """Test get services endpoint"""
        success, response = self.run_test(
            "Get Services",
            "GET",
            "api/services",
            200
        )
        if success and isinstance(response, list) and len(response) >= 4:
            print(f"   ✅ Found {len(response)} services")
            # Check if all required services are present
            service_ids = [service.get('id') for service in response]
            required_services = ['shoe-cleaning', 'shoe-repair', 'sneaker-restoration', 'handbag-cleaning']
            missing_services = [s for s in required_services if s not in service_ids]
            if missing_services:
                print(f"   ⚠️  Missing services: {missing_services}")
            else:
                print(f"   ✅ All required services present")
        return success, response

    def test_get_single_service(self):
        """Test get single service endpoint"""
        return self.run_test(
            "Get Single Service",
            "GET",
            "api/services/shoe-cleaning",
            200
        )

    def test_get_testimonials(self):
        """Test get testimonials endpoint"""
        return self.run_test(
            "Get Testimonials",
            "GET",
            "api/testimonials",
            200
        )

    def test_get_gallery(self):
        """Test get gallery endpoint"""
        return self.run_test(
            "Get Gallery",
            "GET",
            "api/gallery",
            200
        )

    def test_get_business_info(self):
        """Test get business info endpoint"""
        return self.run_test(
            "Get Business Info",
            "GET",
            "api/business-info",
            200
        )

    def test_contact_form_submission(self):
        """Test contact form submission"""
        test_data = {
            "name": f"Test User {datetime.now().strftime('%H%M%S')}",
            "email": "test@example.com",
            "phone": "+91 98765 43210",
            "service": "shoe-cleaning",
            "message": "This is a test inquiry for API testing."
        }
        
        success, response = self.run_test(
            "Contact Form Submission",
            "POST",
            "api/contact",
            200,
            data=test_data
        )
        
        if success and response:
            print(f"   ✅ Contact inquiry created with ID: {response.get('id', 'N/A')}")
        
        return success, response

    def test_get_contact_inquiries(self):
        """Test get contact inquiries endpoint"""
        return self.run_test(
            "Get Contact Inquiries",
            "GET",
            "api/contact",
            200
        )

def main():
    print("🚀 Starting Drycleanspace API Tests")
    print("=" * 50)
    
    tester = DrycleanspaceAPITester()
    
    # Run all tests
    test_results = []
    
    # Basic API tests
    test_results.append(tester.test_api_root())
    test_results.append(tester.test_get_services())
    test_results.append(tester.test_get_single_service())
    test_results.append(tester.test_get_testimonials())
    test_results.append(tester.test_get_gallery())
    test_results.append(tester.test_get_business_info())
    
    # Contact form tests
    test_results.append(tester.test_contact_form_submission())
    test_results.append(tester.test_get_contact_inquiries())
    
    # Print summary
    print("\n" + "=" * 50)
    print(f"📊 Test Summary")
    print(f"Tests run: {tester.tests_run}")
    print(f"Tests passed: {tester.tests_passed}")
    print(f"Tests failed: {tester.tests_run - tester.tests_passed}")
    print(f"Success rate: {(tester.tests_passed / tester.tests_run * 100):.1f}%")
    
    if tester.failed_tests:
        print(f"\n❌ Failed Tests:")
        for failed in tester.failed_tests:
            print(f"   - {failed.get('test', 'Unknown')}: {failed}")
    
    return 0 if tester.tests_passed == tester.tests_run else 1

if __name__ == "__main__":
    sys.exit(main())