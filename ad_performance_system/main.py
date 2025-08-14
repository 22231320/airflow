from flask import Flask, request, jsonify, render_template, send_file
from flask_cors import CORS
import os
import yaml
from pathlib import Path
import traceback
from loguru import logger

from app.services.file_processor import FileProcessor
from app.services.performance_analyzer import PerformanceAnalyzer
from app.services.alert_manager import AlertManager
from app.services.insights_generator import InsightsGenerator
from app.utils.config_loader import ConfigLoader
from app.utils.validators import validate_csv_file

# Initialize Flask app
app = Flask(__name__)
CORS(app)

# Load configuration
config = ConfigLoader.load_config()

# Initialize services
file_processor = FileProcessor(config)
performance_analyzer = PerformanceAnalyzer(config)
alert_manager = AlertManager(config)
insights_generator = InsightsGenerator(config)

# Configure logging
logger.add("logs/app.log", rotation="1 day", retention="30 days", level="INFO")

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        'status': 'healthy',
        'version': '1.0.0',
        'timestamp': pd.Timestamp.now().isoformat()
    })

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Handle CSV file upload and initial processing"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Validate file
        validation_result = validate_csv_file(file, config)
        if not validation_result['valid']:
            return jsonify({'error': validation_result['error']}), 400
        
        # Process file
        logger.info(f"Processing file: {file.filename}")
        processed_data = file_processor.process_csv(file)
        
        if processed_data['success']:
            return jsonify({
                'success': True,
                'file_id': processed_data['file_id'],
                'records_count': processed_data['records_count'],
                'date_range': processed_data['date_range'],
                'columns_found': processed_data['columns_found']
            })
        else:
            return jsonify({'error': processed_data['error']}), 400
            
    except Exception as e:
        logger.error(f"Error uploading file: {str(e)}")
        logger.error(traceback.format_exc())
        return jsonify({'error': 'Internal server error'}), 500

@app.route('/api/analyze/<file_id>', methods=['POST'])
def analyze_performance(file_id):
    """Analyze performance for uploaded file"""
    try:
        # Get analysis parameters
        analysis_params = request.get_json() or {}
        
        logger.info(f"Starting analysis for file: {file_id}")
        
        # Load processed data
        data = file_processor.get_processed_data(file_id)
        if data is None:
            return jsonify({'error': 'File not found'}), 404
        
        # Perform analysis
        analysis_results = performance_analyzer.analyze(data, analysis_params)
        
        # Generate alerts
        alerts = alert_manager.generate_alerts(analysis_results)
        
        # Generate insights and recommendations
        insights = insights_generator.generate_insights(analysis_results, alerts)
        
        # Combine results
        response = {
            'success': True,
            'file_id': file_id,
            'analysis': analysis_results,
            'alerts': alerts,
            'insights': insights,
            'timestamp': pd.Timestamp.now().isoformat()
        }
        
        logger.info(f"Analysis completed for file: {file_id}")
        return jsonify(response)
        
    except Exception as e:
        logger.error(f"Error analyzing file {file_id}: {str(e)}")
        logger.error(traceback.format_exc())
        return jsonify({'error': 'Analysis failed'}), 500

@app.route('/api/dashboard/<file_id>', methods=['GET'])
def get_dashboard_data(file_id):
    """Get dashboard data for file"""
    try:
        # Load processed data and analysis
        data = file_processor.get_processed_data(file_id)
        if data is None:
            return jsonify({'error': 'File not found'}), 404
        
        # Generate dashboard metrics
        dashboard_data = performance_analyzer.get_dashboard_summary(data)
        
        return jsonify({
            'success': True,
            'dashboard': dashboard_data
        })
        
    except Exception as e:
        logger.error(f"Error getting dashboard data: {str(e)}")
        return jsonify({'error': 'Failed to load dashboard'}), 500

@app.route('/api/export/<file_id>', methods=['POST'])
def export_analysis(file_id):
    """Export analysis results"""
    try:
        export_params = request.get_json() or {}
        format_type = export_params.get('format', 'excel')
        
        # Generate export file
        export_path = insights_generator.export_analysis(file_id, format_type)
        
        if export_path and os.path.exists(export_path):
            return send_file(export_path, as_attachment=True)
        else:
            return jsonify({'error': 'Export failed'}), 500
            
    except Exception as e:
        logger.error(f"Error exporting analysis: {str(e)}")
        return jsonify({'error': 'Export failed'}), 500

@app.route('/api/alerts/<file_id>', methods=['GET'])
def get_alerts(file_id):
    """Get alerts for specific file"""
    try:
        alerts = alert_manager.get_alerts(file_id)
        return jsonify({
            'success': True,
            'alerts': alerts
        })
    except Exception as e:
        logger.error(f"Error getting alerts: {str(e)}")
        return jsonify({'error': 'Failed to load alerts'}), 500

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    # Create necessary directories
    os.makedirs('logs', exist_ok=True)
    os.makedirs('data/uploads', exist_ok=True)
    os.makedirs('data/processed', exist_ok=True)
    os.makedirs('data/exports', exist_ok=True)
    
    # Import pandas here to avoid circular imports
    import pandas as pd
    
    app.run(debug=True, host='0.0.0.0', port=5000)