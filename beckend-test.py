import requests
import sys
import os
from datetime import datetime
import tempfile
from PIL import Image
import io

class VeriEasyAPITester:
    def __init__(self, base_url="https://verify-id-app.preview.emergentagent.com"):
        self.base_url = base_url
        self.tests_run = 0
        self.tests_passed = 0
        self.failed_tests = []

    def run_test(self, name, method, endpoint, expected_status, data=None, files=None):
        """Run a single API test"""
        url = f"{self.base_url}/{endpoint}"
        headers = {}
        
        
        if not files:
            headers['Content-Type'] = 'application/json'

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers)
            elif method == 'POST':
                if files:
                    response = requests.post(url, data=data, files=files)
                else:
                    response = requests.post(url, json=data, headers=headers)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    print(f"   Response: {response_data}")
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                print(f"   Response: {response.text}")
                self.failed_tests.append({
                    "test": name,
                    "expected": expected_status,
                    "actual": response.status_code,
                    "response": response.text
                })
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            self.failed_tests.append({
                "test": name,
                "error": str(e)
            })
            return False, {}

    def create_test_image(self, filename="test_image.jpg"):
        """Create a test image file"""
        
        img = Image.new('RGB', (100, 100), color='red')
        img_bytes = io.BytesIO()
        img.save(img_bytes, format='JPEG')
        img_bytes.seek(0)
        return img_bytes

    def test_root_endpoint(self):
        """Test root API endpoint"""
        return self.run_test("Root Endpoint", "GET", "api/", 200)

    def test_status_endpoints(self):
        """Test status check endpoints"""
        
        success, response = self.run_test(
            "Create Status Check",
            "POST",
            "api/status",
            200,
            data={"client_name": "test_client"}
        )
        
        if success:
            
            self.run_test("Get Status Checks", "GET", "api/status", 200)
        
        return success

    def test_kyc_verification_success(self):
        """Test successful KYC verification with both files"""
        
        id_card_file = self.create_test_image("id_card.jpg")
        selfie_file = self.create_test_image("selfie.jpg")
        
        data = {
            'name': 'John Doe',
            'email': 'john.doe@example.com'
        }
        
        files = {
            'id_card': ('id_card.jpg', id_card_file, 'image/jpeg'),
            'selfie': ('selfie.jpg', selfie_file, 'image/jpeg')
        }
        
        success, response = self.run_test(
            "KYC Verification - Success Case",
            "POST",
            "api/verify",
            200,
            data=data,
            files=files
        )
        
        if success:
            
            if response.get('status') == 'Approved':
                print("   ✅ Verification status is Approved as expected")
            else:
                print(f"   ❌ Expected 'Approved' status, got '{response.get('status')}'")
                return False
                
            if 'verification_id' in response:
                print("   ✅ Verification ID present in response")
            else:
                print("   ❌ Verification ID missing from response")
                return False
        
        return success

    def test_kyc_verification_rejection(self):
        """Test KYC verification rejection (missing files)"""
        data = {
            'name': 'Jane Doe',
            'email': 'jane.doe@example.com'
        }
        
        
        files = {
            'id_card': ('', io.BytesIO(), 'image/jpeg'),
            'selfie': ('', io.BytesIO(), 'image/jpeg')
        }
        
        success, response = self.run_test(
            "KYC Verification - Rejection Case",
            "POST",
            "api/verify",
            200,  
            data=data,
            files=files
        )
        
        if success:
            
            if response.get('status') == 'Rejected':
                print("   ✅ Verification status is Rejected as expected")
            else:
                print(f"   ❌ Expected 'Rejected' status, got '{response.get('status')}'")
                return False
        
        return success

    def test_get_verifications(self):
        """Test getting all verifications"""
        return self.run_test("Get All Verifications", "GET", "api/verifications", 200)

    def test_invalid_email_format(self):
        """Test KYC verification with invalid email"""
        id_card_file = self.create_test_image("id_card.jpg")
        selfie_file = self.create_test_image("selfie.jpg")
        
        data = {
            'name': 'Invalid Email User',
            'email': 'invalid-email'  
        }
        
        files = {
            'id_card': ('id_card.jpg', id_card_file, 'image/jpeg'),
            'selfie': ('selfie.jpg', selfie_file, 'image/jpeg')
        }
        
        
        return self.run_test(
            "KYC Verification - Invalid Email",
            "POST",
            "api/verify",
            422,
            data=data,
            files=files
        )

def main():
    print("🚀 Starting VeriEasy API Testing...")
    print("=" * 50)
    
    tester = VeriEasyAPITester()
    
    
    tests = [
        tester.test_root_endpoint,
        tester.test_status_endpoints,
        tester.test_kyc_verification_success,
        tester.test_kyc_verification_rejection,
        tester.test_get_verifications,
        tester.test_invalid_email_format
    ]
    
    for test in tests:
        try:
            test()
        except Exception as e:
            print(f"❌ Test failed with exception: {str(e)}")
            tester.failed_tests.append({
                "test": test.__name__,
                "error": str(e)
            })
    
    
    print("\n" + "=" * 50)
    print(f"📊 Final Results:")
    print(f"   Tests Run: {tester.tests_run}")
    print(f"   Tests Passed: {tester.tests_passed}")
    print(f"   Tests Failed: {tester.tests_run - tester.tests_passed}")
    print(f"   Success Rate: {(tester.tests_passed/tester.tests_run)*100:.1f}%")
    
    if tester.failed_tests:
        print(f"\n❌ Failed Tests:")
        for failure in tester.failed_tests:
            print(f"   - {failure}")
    
    return 0 if tester.tests_passed == tester.tests_run else 1

if __name__ == "__main__":
    sys.exit(main())