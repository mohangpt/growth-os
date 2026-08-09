#!/usr/bin/env python3
import sys
import time
import requests

def run_tests():
    print("==================================================")
    print("🧪 QA Automation - QC Growth OS Pipeline Validation")
    print("==================================================")
    
    odoo_url = "http://localhost:8069"
    api_docs_url = "http://localhost:8000/docs"
    metrics_url = "http://localhost:8000/api/v1/metrics/daypart"
    bleeding_url = "http://localhost:8000/api/v1/alerts/bleeding"
    pause_url_template = "http://localhost:8000/api/v1/campaigns/{sku}/pause"

    tests_passed = 0
    total_tests = 5

    # Test 1: Check Odoo Web Root
    print("\n[Test 1/5] Checking Odoo 17 Web Server status...")
    try:
        res = requests.get(odoo_url, timeout=5, allow_redirects=True)
        assert res.status_code == 200, f"Expected 200 OK, got {res.status_code}"
        print(f"  ✅ PASS: Odoo web server returned {res.status_code} OK")
        tests_passed += 1
    except Exception as e:
        print(f"  ❌ FAIL: Odoo web server check failed - {e}")

    # Test 2: Check FastAPI Analytics API Docs
    print("\n[Test 2/5] Checking FastAPI Analytics API Docs endpoint...")
    try:
        res = requests.get(api_docs_url, timeout=5)
        assert res.status_code == 200, f"Expected 200 OK, got {res.status_code}"
        print(f"  ✅ PASS: Analytics API Docs returned {res.status_code} OK")
        tests_passed += 1
    except Exception as e:
        print(f"  ❌ FAIL: Analytics API Docs check failed - {e}")

    # Test 3: Check Daypart Metrics Endpoint
    print("\n[Test 3/5] Checking GET /api/v1/metrics/daypart endpoint...")
    try:
        res = requests.get(metrics_url, timeout=5)
        assert res.status_code == 200, f"Expected 200 OK, got {res.status_code}"
        data = res.json()
        assert isinstance(data, list), "Response should be a list of hourly metrics"
        print(f"  ✅ PASS: Daypart metrics endpoint returned {res.status_code} OK ({len(data)} hourly records)")
        tests_passed += 1
    except Exception as e:
        print(f"  ❌ FAIL: Daypart metrics check failed - {e}")

    # Test 4: Check Bleeding Alerts Endpoint
    print("\n[Test 4/5] Checking GET /api/v1/alerts/bleeding endpoint...")
    try:
        res = requests.get(bleeding_url, timeout=5)
        assert res.status_code == 200, f"Expected 200 OK, got {res.status_code}"
        alerts = res.json()
        assert isinstance(alerts, list), "Response should be a list of bleeding alerts"
        print(f"  ✅ PASS: Bleeding alerts endpoint returned {res.status_code} OK ({len(alerts)} alerts active)")
        tests_passed += 1
    except Exception as e:
        print(f"  ❌ FAIL: Bleeding alerts check failed - {e}")

    # Test 5: Check Campaign Pause POST Endpoint
    print("\n[Test 5/5] Checking POST /api/v1/campaigns/{sku}/pause endpoint...")
    try:
        test_sku = "SKU-MILK-1L"
        res = requests.post(pause_url_template.format(sku=test_sku), timeout=5)
        assert res.status_code == 200, f"Expected 200 OK, got {res.status_code}"
        body = res.json()
        assert body.get("status") == "success", "Expected status='success' in response JSON"
        print(f"  ✅ PASS: Campaign pause endpoint returned {res.status_code} OK for SKU '{test_sku}'")
        tests_passed += 1
    except Exception as e:
        print(f"  ❌ FAIL: Campaign pause check failed - {e}")

    print("\n==================================================")
    print(f"📊 SUMMARY: {tests_passed}/{total_tests} Tests Passed")
    print("==================================================")

    if tests_passed == total_tests:
        print("🎉 ALL TESTS PASSED SUCCESSFULLY!")
        sys.exit(0)
    else:
        print("⚠️ SOME TESTS FAILED. Check server logs.")
        sys.exit(1)

if __name__ == "__main__":
    run_tests()
