#!/usr/bin/env python3
"""
Test script for Ad Performance Analysis System
Verifies that all components are working correctly
"""

import sys
import os
from pathlib import Path

# Add the current directory to Python path
sys.path.insert(0, str(Path(__file__).parent))

def test_imports():
    """Test that all modules can be imported successfully"""
    print("Testing imports...")
    
    try:
        from app.utils.config_loader import ConfigLoader
        print("✅ ConfigLoader imported successfully")
        
        from app.utils.validators import validate_csv_file
        print("✅ Validators imported successfully")
        
        from app.services.file_processor import FileProcessor
        print("✅ FileProcessor imported successfully")
        
        from app.services.performance_analyzer import PerformanceAnalyzer
        print("✅ PerformanceAnalyzer imported successfully")
        
        from app.services.alert_manager import AlertManager
        print("✅ AlertManager imported successfully")
        
        from app.services.insights_generator import InsightsGenerator
        print("✅ InsightsGenerator imported successfully")
        
        return True
    except ImportError as e:
        print(f"❌ Import error: {e}")
        return False

def test_configuration():
    """Test configuration loading"""
    print("\nTesting configuration...")
    
    try:
        from app.utils.config_loader import ConfigLoader
        config = ConfigLoader.load_config()
        print("✅ Configuration loaded successfully")
        
        # Check required sections
        required_sections = ['alert_thresholds', 'file_processing', 'required_columns']
        for section in required_sections:
            if section in config:
                print(f"✅ Configuration section '{section}' found")
            else:
                print(f"❌ Configuration section '{section}' missing")
                return False
        
        return True
    except Exception as e:
        print(f"❌ Configuration error: {e}")
        return False

def test_services():
    """Test service initialization"""
    print("\nTesting service initialization...")
    
    try:
        from app.utils.config_loader import ConfigLoader
        from app.services.file_processor import FileProcessor
        from app.services.performance_analyzer import PerformanceAnalyzer
        from app.services.alert_manager import AlertManager
        from app.services.insights_generator import InsightsGenerator
        
        config = ConfigLoader.load_config()
        
        # Initialize services
        file_processor = FileProcessor(config)
        print("✅ FileProcessor initialized")
        
        performance_analyzer = PerformanceAnalyzer(config)
        print("✅ PerformanceAnalyzer initialized")
        
        alert_manager = AlertManager(config)
        print("✅ AlertManager initialized")
        
        insights_generator = InsightsGenerator(config)
        print("✅ InsightsGenerator initialized")
        
        return True
    except Exception as e:
        print(f"❌ Service initialization error: {e}")
        return False

def test_sample_data():
    """Test with sample data"""
    print("\nTesting with sample data...")
    
    try:
        import pandas as pd
        from app.utils.config_loader import ConfigLoader
        from app.services.performance_analyzer import PerformanceAnalyzer
        
        # Load sample data
        sample_file = Path("sample_data/sample_ad_performance.csv")
        if not sample_file.exists():
            print("❌ Sample data file not found")
            return False
        
        df = pd.read_csv(sample_file)
        print(f"✅ Sample data loaded: {len(df)} records")
        
        # Test analysis
        config = ConfigLoader.load_config()
        analyzer = PerformanceAnalyzer(config)
        
        # Convert date column
        df['Date'] = pd.to_datetime(df['Date'])
        
        # Run analysis
        results = analyzer.analyze(df)
        print(f"✅ Analysis completed")
        print(f"   - Summary metrics: {len(results['summary'])} items")
        print(f"   - Performance drops: {len(results['performance_drops'])} items")
        print(f"   - Top performers: {len(results['top_performers'])} items")
        
        return True
    except Exception as e:
        print(f"❌ Sample data test error: {e}")
        return False

def test_flask_app():
    """Test Flask application initialization"""
    print("\nTesting Flask application...")
    
    try:
        from main import app
        print("✅ Flask application imported successfully")
        
        # Test app configuration
        if app.config:
            print("✅ Flask app configured")
        
        return True
    except Exception as e:
        print(f"❌ Flask app error: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 60)
    print("🧪 Ad Performance Analysis System - Component Tests")
    print("=" * 60)
    
    tests = [
        test_imports,
        test_configuration,
        test_services,
        test_sample_data,
        test_flask_app
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
    
    print("\n" + "=" * 60)
    print(f"🎯 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("✅ All tests passed! System is ready to use.")
        print("🚀 Run 'python3 run.py' to start the application")
    else:
        print("❌ Some tests failed. Please check the errors above.")
        return 1
    
    print("=" * 60)
    return 0

if __name__ == '__main__':
    sys.exit(main())