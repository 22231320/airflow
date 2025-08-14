#!/usr/bin/env python3
"""
Simple test script to verify the Ad Performance Analysis System components
"""

import sys
import os
import pandas as pd
from datetime import datetime, timedelta

# Add the app directory to the Python path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

def test_imports():
    """Test that all modules can be imported."""
    print("Testing module imports...")
    
    try:
        from app.utils.csv_parser import CSVParser
        from app.utils.performance_analyzer import PerformanceAnalyzer
        from app.utils.alert_generator import AlertGenerator
        from app.utils.recommendation_engine import RecommendationEngine
        from app.services.analysis_service import AnalysisService
        print("✅ All modules imported successfully")
        return True
    except ImportError as e:
        print(f"❌ Import failed: {e}")
        return False

def test_csv_parser():
    """Test CSV parser functionality."""
    print("\nTesting CSV parser...")
    
    try:
        from app.utils.csv_parser import CSVParser
        
        # Create sample data
        sample_data = {
            'Ad unit': ['Test_Unit_1', 'Test_Unit_2', 'Test_Unit_1'],
            'Date': ['2025-08-14', '2025-08-14', '2025-08-15'],
            'Total code served count': [1000, 2000, 1500],
            'Unfilled impressions': [50, 100, 75],
            'Total revenue': ['$10.50', '$25.00', '$15.75'],
            'Total CTR': ['2.5%', '1.8%', '2.1%'],
            'Total ad requests': [1100, 2200, 1650],
            'Total fill rate': ['95.5%', '95.5%', '95.5%']
        }
        
        # Create DataFrame and save as CSV
        df = pd.DataFrame(sample_data)
        test_file = 'test_data.csv'
        df.to_csv(test_file, index=False)
        
        # Test parser
        parser = CSVParser()
        parsed_df, metadata = parser.parse_file(test_file)
        
        # Clean up
        os.remove(test_file)
        
        print(f"✅ CSV parser test passed. Parsed {len(parsed_df)} rows")
        print(f"   Metadata: {metadata['total_rows']} rows, {metadata['ad_units_count']} ad units")
        return True
        
    except Exception as e:
        print(f"❌ CSV parser test failed: {e}")
        return False

def test_performance_analyzer():
    """Test performance analyzer functionality."""
    print("\nTesting performance analyzer...")
    
    try:
        from app.utils.performance_analyzer import PerformanceAnalyzer
        
        # Create test data
        test_data = {
            'ad_unit': ['Unit_A', 'Unit_A', 'Unit_B', 'Unit_B'],
            'date': [datetime.now() - timedelta(days=2), datetime.now() - timedelta(days=1),
                    datetime.now() - timedelta(days=2), datetime.now() - timedelta(days=1)],
            'impressions': [1000, 800, 2000, 1500],
            'revenue': [50.0, 40.0, 100.0, 75.0],
            'ctr': [0.025, 0.020, 0.030, 0.025],
            'fill_rate': [0.95, 0.90, 0.98, 0.92],
            'ad_requests': [1050, 890, 2040, 1630]
        }
        
        df = pd.DataFrame(test_data)
        
        # Test analyzer
        analyzer = PerformanceAnalyzer()
        results = analyzer.analyze_performance(df)
        
        print(f"✅ Performance analyzer test passed")
        print(f"   Performance score: {results.get('performance_score', 'N/A')}")
        print(f"   Performance drops: {len(results.get('performance_drops', []))}")
        print(f"   Performance increases: {len(results.get('performance_increases', []))}")
        return True
        
    except Exception as e:
        print(f"❌ Performance analyzer test failed: {e}")
        return False

def test_alert_generator():
    """Test alert generator functionality."""
    print("\nTesting alert generator...")
    
    try:
        from app.utils.alert_generator import AlertGenerator
        
        # Create test analysis results
        test_results = {
            'performance_drops': [
                {
                    'ad_unit': 'Test_Unit',
                    'metric': 'revenue',
                    'current_value': 40.0,
                    'previous_value': 50.0,
                    'change_percentage': -20.0,
                    'severity': 'high',
                    'date': datetime.now(),
                    'message': 'Test revenue drop'
                }
            ],
            'anomalies': [],
            'trends': {}
        }
        
        # Test alert generator
        generator = AlertGenerator()
        alerts = generator.generate_alerts(test_results)
        
        print(f"✅ Alert generator test passed")
        print(f"   Generated {len(alerts)} alerts")
        if alerts:
            print(f"   First alert: {alerts[0].severity.value} - {alerts[0].message}")
        return True
        
    except Exception as e:
        print(f"❌ Alert generator test failed: {e}")
        return False

def test_recommendation_engine():
    """Test recommendation engine functionality."""
    print("\nTesting recommendation engine...")
    
    try:
        from app.utils.recommendation_engine import RecommendationEngine
        
        # Create test analysis results
        test_results = {
            'performance_drops': [
                {
                    'ad_unit': 'Test_Unit',
                    'metric': 'revenue',
                    'current_value': 40.0,
                    'previous_value': 50.0,
                    'change_percentage': -20.0,
                    'severity': 'high',
                    'date': datetime.now(),
                    'message': 'Test revenue drop'
                }
            ],
            'top_performers': [
                {'ad_unit': 'Top_Unit', 'revenue': 100.0}
            ],
            'correlations': {'revenue_vs_fill_rate': 0.85},
            'trends': {},
            'anomalies': []
        }
        
        # Test recommendation engine
        engine = RecommendationEngine()
        recommendations = engine.generate_recommendations(test_results, [])
        
        print(f"✅ Recommendation engine test passed")
        print(f"   Generated {len(recommendations)} recommendations")
        if recommendations:
            print(f"   First recommendation: {recommendations[0].title}")
        return True
        
    except Exception as e:
        print(f"❌ Recommendation engine test failed: {e}")
        return False

def test_analysis_service():
    """Test the main analysis service."""
    print("\nTesting analysis service...")
    
    try:
        from app.services.analysis_service import AnalysisService
        
        # Create test data
        test_data = {
            'ad_unit': ['Unit_A', 'Unit_A', 'Unit_B', 'Unit_B'],
            'date': [datetime.now() - timedelta(days=2), datetime.now() - timedelta(days=1),
                    datetime.now() - timedelta(days=2), datetime.now() - timedelta(days=1)],
            'impressions': [1000, 800, 2000, 1500],
            'revenue': [50.0, 40.0, 100.0, 75.0],
            'ctr': [0.025, 0.020, 0.030, 0.025],
            'fill_rate': [0.95, 0.90, 0.98, 0.92],
            'ad_requests': [1050, 890, 2040, 1630]
        }
        
        df = pd.DataFrame(test_data)
        test_file = 'test_service_data.csv'
        df.to_csv(test_file, index=False)
        
        # Test service
        service = AnalysisService()
        result = service.analyze_file(test_file)
        
        # Clean up
        os.remove(test_file)
        
        print(f"✅ Analysis service test passed")
        print(f"   Analysis ID: {result.analysis_id}")
        print(f"   Performance score: {result.performance_score}")
        print(f"   Alerts: {len(result.alerts)}")
        print(f"   Recommendations: {len(result.recommendations)}")
        return True
        
    except Exception as e:
        print(f"❌ Analysis service test failed: {e}")
        return False

def main():
    """Run all tests."""
    print("🧪 Ad Performance Analysis System - Component Tests")
    print("=" * 60)
    
    tests = [
        test_imports,
        test_csv_parser,
        test_performance_analyzer,
        test_alert_generator,
        test_recommendation_engine,
        test_analysis_service
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        try:
            if test():
                passed += 1
        except Exception as e:
            print(f"❌ Test {test.__name__} crashed: {e}")
    
    print("\n" + "=" * 60)
    print(f"📊 Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! The system is ready to use.")
        return True
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        return False

if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)