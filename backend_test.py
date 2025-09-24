import requests
import sys
import json
from datetime import datetime
import os

class HealthDocAnalysisAPITester:
    def __init__(self, base_url="https://medidocs-3.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0
        self.created_analysis_id = None

    def run_test(self, name, method, endpoint, expected_status, data=None, files=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}" if endpoint else self.api_url
        headers = {}
        if data and not files:
            headers['Content-Type'] = 'application/json'

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=30)
            elif method == 'POST':
                if files:
                    response = requests.post(url, files=files, timeout=60)  # Longer timeout for file upload
                else:
                    response = requests.post(url, json=data, headers=headers, timeout=30)
            elif method == 'DELETE':
                response = requests.delete(url, headers=headers, timeout=30)

            success = response.status_code == expected_status
            if success:
                self.tests_passed += 1
                print(f"✅ Passed - Status: {response.status_code}")
                try:
                    response_data = response.json()
                    if method == 'POST' and endpoint == 'analyze-document' and 'id' in response_data:
                        self.created_analysis_id = response_data['id']
                        print(f"   Created analysis ID: {self.created_analysis_id}")
                    return True, response_data
                except:
                    return True, {}
            else:
                print(f"❌ Failed - Expected {expected_status}, got {response.status_code}")
                try:
                    error_detail = response.json()
                    print(f"   Error: {error_detail}")
                except:
                    print(f"   Response text: {response.text[:200]}")
                return False, {}

        except Exception as e:
            print(f"❌ Failed - Error: {str(e)}")
            return False, {}

    def test_root_endpoint(self):
        """Test the root API endpoint"""
        success, response = self.run_test(
            "Root API Endpoint",
            "GET",
            "",
            200
        )
        return success

    def test_analyze_document(self):
        """Test document analysis with sample health report"""
        print("\n📄 Preparing sample health document for analysis...")
        
        # Check if sample file exists
        sample_file_path = "/tmp/sample_health_report.txt"
        if not os.path.exists(sample_file_path):
            print(f"❌ Sample file not found at {sample_file_path}")
            return False
        
        try:
            with open(sample_file_path, 'rb') as f:
                files = {'file': ('sample_health_report.txt', f, 'text/plain')}
                success, response = self.run_test(
                    "Document Analysis",
                    "POST",
                    "analyze-document",
                    200,
                    files=files
                )
                
                if success and response:
                    print(f"   Analysis Summary: {response.get('analysis_summary', 'N/A')[:100]}...")
                    print(f"   Key Insights Count: {len(response.get('key_insights', []))}")
                    print(f"   Health Tips Count: {len(response.get('health_tips', []))}")
                    print(f"   Recommendations Count: {len(response.get('recommendations', []))}")
                    print(f"   Risk Assessments Count: {len(response.get('risk_assessments', []))}")
                    print(f"   Important Findings Count: {len(response.get('important_findings', []))}")
                
                return success
        except Exception as e:
            print(f"❌ Error reading sample file: {str(e)}")
            return False

    def test_get_analyses(self):
        """Test getting all analyses"""
        success, response = self.run_test(
            "Get All Analyses",
            "GET",
            "analyses",
            200
        )
        
        if success and response:
            print(f"   Found {len(response)} analyses")
            if len(response) > 0:
                print(f"   Latest analysis: {response[0].get('filename', 'N/A')}")
        
        return success

    def test_get_specific_analysis(self):
        """Test getting a specific analysis"""
        if not self.created_analysis_id:
            print("⚠️  Skipping specific analysis test - no analysis ID available")
            return True
        
        success, response = self.run_test(
            "Get Specific Analysis",
            "GET",
            f"analysis/{self.created_analysis_id}",
            200
        )
        
        if success and response:
            print(f"   Retrieved analysis: {response.get('filename', 'N/A')}")
        
        return success

    def test_delete_analysis(self):
        """Test deleting an analysis"""
        if not self.created_analysis_id:
            print("⚠️  Skipping delete test - no analysis ID available")
            return True
        
        success, response = self.run_test(
            "Delete Analysis",
            "DELETE",
            f"analysis/{self.created_analysis_id}",
            200
        )
        
        if success:
            print("   Analysis deleted successfully")
        
        return success

    def test_invalid_file_type(self):
        """Test uploading invalid file type"""
        print("\n📄 Testing invalid file type...")
        
        try:
            # Create a temporary invalid file
            invalid_content = b"This is not a valid document type"
            files = {'file': ('test.xyz', invalid_content, 'application/xyz')}
            
            success, response = self.run_test(
                "Invalid File Type",
                "POST",
                "analyze-document",
                400,  # Expecting 400 Bad Request
                files=files
            )
            
            return success
        except Exception as e:
            print(f"❌ Error testing invalid file type: {str(e)}")
            return False

    def test_nonexistent_analysis(self):
        """Test getting non-existent analysis"""
        fake_id = "nonexistent-analysis-id"
        success, response = self.run_test(
            "Get Non-existent Analysis",
            "GET",
            f"analysis/{fake_id}",
            404  # Expecting 404 Not Found
        )
        
        return success

def main():
    print("🏥 Starting Health Document Analysis API Tests")
    print("=" * 60)
    
    # Setup
    tester = HealthDocAnalysisAPITester()
    
    # Run all tests
    tests = [
        ("Root Endpoint", tester.test_root_endpoint),
        ("Document Analysis", tester.test_analyze_document),
        ("Get All Analyses", tester.test_get_analyses),
        ("Get Specific Analysis", tester.test_get_specific_analysis),
        ("Invalid File Type", tester.test_invalid_file_type),
        ("Non-existent Analysis", tester.test_nonexistent_analysis),
        ("Delete Analysis", tester.test_delete_analysis),
    ]
    
    results = []
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} failed with exception: {str(e)}")
            results.append((test_name, False))
    
    # Print final results
    print("\n" + "=" * 60)
    print("📊 FINAL TEST RESULTS")
    print("=" * 60)
    
    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{status} - {test_name}")
    
    passed_count = sum(1 for _, passed in results if passed)
    total_count = len(results)
    
    print(f"\n📈 Overall Results: {passed_count}/{total_count} tests passed")
    print(f"🎯 Success Rate: {(passed_count/total_count)*100:.1f}%")
    
    if passed_count == total_count:
        print("🎉 All tests passed! Backend API is working correctly.")
        return 0
    else:
        print("⚠️  Some tests failed. Please check the issues above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())