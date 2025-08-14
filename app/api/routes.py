from flask import Blueprint, request, jsonify, current_app
import os
import logging
from werkzeug.utils import secure_filename
from datetime import datetime
import traceback

from app.services.analysis_service import AnalysisService

logger = logging.getLogger(__name__)

api_bp = Blueprint('api', __name__)

# Initialize services
analysis_service = AnalysisService()

# Allowed file extensions
ALLOWED_EXTENSIONS = {'csv'}

def allowed_file(filename):
    """Check if file extension is allowed."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@api_bp.route('/upload', methods=['POST'])
def upload_file():
    """Upload and analyze CSV file."""
    try:
        # Check if file was uploaded
        if 'file' not in request.files:
            return jsonify({
                'error': 'No file provided',
                'message': 'Please select a CSV file to upload'
            }), 400
        
        file = request.files['file']
        
        # Check if file was selected
        if file.filename == '':
            return jsonify({
                'error': 'No file selected',
                'message': 'Please select a CSV file'
            }), 400
        
        # Check file extension
        if not allowed_file(file.filename):
            return jsonify({
                'error': 'Invalid file type',
                'message': 'Only CSV files are allowed'
            }), 400
        
        # Secure filename and save file
        filename = secure_filename(file.filename)
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f"{timestamp}_{filename}"
        
        upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file.save(upload_path)
        
        logger.info(f"File uploaded successfully: {upload_path}")
        
        # Analyze the file
        try:
            analysis_result = analysis_service.analyze_file(upload_path)
            
            # Get summary for response
            summary = analysis_service.get_analysis_summary(analysis_result)
            
            # Save processed file
            processed_path = os.path.join(
                current_app.config['PROCESSED_FOLDER'], 
                f"processed_{filename}"
            )
            
            # Move file to processed folder
            os.rename(upload_path, processed_path)
            
            return jsonify({
                'success': True,
                'message': 'File analyzed successfully',
                'analysis_id': analysis_result.analysis_id,
                'summary': summary,
                'file_path': processed_path
            }), 200
            
        except Exception as analysis_error:
            logger.error(f"Analysis error: {str(analysis_error)}")
            # Clean up uploaded file on analysis error
            if os.path.exists(upload_path):
                os.remove(upload_path)
            
            return jsonify({
                'error': 'Analysis failed',
                'message': str(analysis_error),
                'details': 'Please check your CSV file format and try again'
            }), 500
        
    except Exception as e:
        logger.error(f"Upload error: {str(e)}")
        logger.error(traceback.format_exc())
        
        return jsonify({
            'error': 'Upload failed',
            'message': 'An unexpected error occurred during file upload',
            'details': str(e)
        }), 500

@api_bp.route('/analysis/<analysis_id>', methods=['GET'])
def get_analysis(analysis_id):
    """Get analysis results by ID."""
    try:
        # For now, return a placeholder response
        # In a real implementation, you'd store and retrieve analysis results
        return jsonify({
            'error': 'Not implemented',
            'message': 'Analysis retrieval not yet implemented'
        }), 501
        
    except Exception as e:
        logger.error(f"Error retrieving analysis: {str(e)}")
        return jsonify({
            'error': 'Retrieval failed',
            'message': 'An error occurred while retrieving analysis results'
        }), 500

@api_bp.route('/export/<analysis_id>', methods=['POST'])
def export_analysis(analysis_id):
    """Export analysis results in specified format."""
    try:
        data = request.get_json()
        export_format = data.get('format', 'json')
        
        if export_format not in ['json', 'csv', 'excel']:
            return jsonify({
                'error': 'Invalid format',
                'message': 'Supported formats: json, csv, excel'
            }), 400
        
        # For now, return a placeholder response
        # In a real implementation, you'd retrieve and export the analysis
        return jsonify({
            'error': 'Not implemented',
            'message': 'Export functionality not yet implemented'
        }), 501
        
    except Exception as e:
        logger.error(f"Error exporting analysis: {str(e)}")
        return jsonify({
            'error': 'Export failed',
            'message': 'An error occurred while exporting analysis results'
        }), 500

@api_bp.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat(),
        'service': 'Ad Performance Analysis System'
    }), 200

@api_bp.route('/sample-data', methods=['GET'])
def get_sample_data():
    """Get sample CSV data structure for reference."""
    sample_data = {
        'columns': [
            'Ad unit',
            'Date',
            'Total code served count',
            'Unfilled impressions',
            'Total revenue',
            'Total CTR',
            'Total ad requests',
            'Total fill rate'
        ],
        'sample_rows': [
            {
                'Ad unit': 'JJ_Jagran_Inter_Mob_New_JJT',
                'Date': '2025-08-14',
                'Total code served count': '15000',
                'Unfilled impressions': '500',
                'Total revenue': '$45.67',
                'Total CTR': '2.5%',
                'Total ad requests': '16000',
                'Total fill rate': '93.75%'
            },
            {
                'Ad unit': 'JJ_esakal_Inter_R_New_III_JJT',
                'Date': '2025-08-14',
                'Total code served count': '12000',
                'Unfilled impressions': '800',
                'Total revenue': '$38.92',
                'Total CTR': '1.8%',
                'Total ad requests': '13000',
                'Total fill rate': '92.31%'
            }
        ],
        'description': 'This is the expected format for Google Ad Manager CSV exports. The system will automatically detect and map columns based on common naming patterns.'
    }
    
    return jsonify(sample_data), 200