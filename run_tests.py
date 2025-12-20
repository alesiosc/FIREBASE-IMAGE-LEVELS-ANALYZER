#!/usr/bin/env python3
\"\"\"
Test runner for the Firebase Image Levels Analyzer project.
This script runs all unit and integration tests for the backend services.
\"\"\"\"

import unittest
import sys
import os

# Add the services directory to the Python path
services_path = os.path.join(os.path.dirname(__file__), 'packages', 'analysis-service')
sys.path.insert(0, services_path)

def run_all_tests():
    \"\"\"Discover and run all tests in the tests directory.\"\"\"
    print(\"Starting test discovery and execution...\")
    print(\"=\"*50)
    
    # Discover tests in the tests directory
    loader = unittest.TestLoader()
    start_dir = os.path.join(services_path, 'tests')
    suite = loader.discover(start_dir, pattern='test_*.py')
    
    # Run the tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print(\"=\"*50)
    print(f\"Tests run: {result.testsRun}\")
    print(f\"Failures: {len(result.failures)}\")
    print(f\"Errors: {len(result.errors)}\")
    
    if result.failures:
        print(\"\\nFailures:\")
        for test, traceback in result.failures:
            print(f\"  {test}: {traceback}\")
    
    if result.errors:
        print(\"\\nErrors:\")
        for test, traceback in result.errors:
            print(f\"  {test}: {traceback}\")
    
    return len(result.failures) == 0 and len(result.errors) == 0

if __name__ == '__main__':
    success = run_all_tests()
    sys.exit(0 if success else 1)