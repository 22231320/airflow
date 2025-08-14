import pandas as pd
import os
from typing import Dict, Any, List
from werkzeug.datastructures import FileStorage

def validate_csv_file(file: FileStorage, config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Validate uploaded CSV file
    
    Args:
        file: Uploaded file object
        config: System configuration
        
    Returns:
        Dictionary with validation results
    """
    result = {
        'valid': False,
        'error': None,
        'warnings': []
    }
    
    try:
        # Check file extension
        if not file.filename.lower().endswith('.csv'):
            result['error'] = 'File must be a CSV format'
            return result
        
        # Check file size
        max_size_mb = config.get('file_processing', {}).get('max_file_size_mb', 100)
        file.seek(0, os.SEEK_END)
        file_size_mb = file.tell() / (1024 * 1024)
        file.seek(0)  # Reset file pointer
        
        if file_size_mb > max_size_mb:
            result['error'] = f'File size ({file_size_mb:.1f}MB) exceeds maximum allowed size ({max_size_mb}MB)'
            return result
        
        # Try to read the CSV
        try:
            # Read first few rows to validate structure
            df_sample = pd.read_csv(file, nrows=10)
            file.seek(0)  # Reset file pointer
        except Exception as e:
            result['error'] = f'Error reading CSV file: {str(e)}'
            return result
        
        # Check for required columns
        required_columns = config.get('required_columns', [])
        missing_columns = []
        
        for col in required_columns:
            if col not in df_sample.columns:
                missing_columns.append(col)
        
        if missing_columns:
            result['error'] = f'Missing required columns: {", ".join(missing_columns)}'
            return result
        
        # Check for empty file
        if len(df_sample) == 0:
            result['error'] = 'CSV file is empty'
            return result
        
        # Validate data types and formats
        validation_warnings = validate_data_types(df_sample, config)
        result['warnings'].extend(validation_warnings)
        
        result['valid'] = True
        return result
        
    except Exception as e:
        result['error'] = f'Validation error: {str(e)}'
        return result

def validate_data_types(df: pd.DataFrame, config: Dict[str, Any]) -> List[str]:
    """
    Validate data types and formats in the CSV
    
    Args:
        df: DataFrame with sample data
        config: System configuration
        
    Returns:
        List of validation warnings
    """
    warnings = []
    
    # Check for date column
    if 'Date' in df.columns:
        try:
            pd.to_datetime(df['Date'])
        except:
            warnings.append('Date column may contain invalid date formats')
    
    # Check numeric columns
    numeric_columns = [
        'Total code served count',
        'Unfilled impressions',
        'Total revenue',
        'Total CTR',
        'Total ad requests',
        'Total fill rate'
    ]
    
    for col in numeric_columns:
        if col in df.columns:
            # Check if column can be converted to numeric
            try:
                pd.to_numeric(df[col], errors='coerce')
            except:
                warnings.append(f'Column "{col}" may contain non-numeric values')
            
            # Check for negative values where they shouldn't exist
            if col in ['Total code served count', 'Total ad requests', 'Unfilled impressions']:
                try:
                    numeric_values = pd.to_numeric(df[col], errors='coerce')
                    if (numeric_values < 0).any():
                        warnings.append(f'Column "{col}" contains negative values')
                except:
                    pass
    
    # Check for percentage columns
    percentage_columns = ['Total CTR', 'Total fill rate']
    for col in percentage_columns:
        if col in df.columns:
            try:
                numeric_values = pd.to_numeric(df[col], errors='coerce')
                if (numeric_values > 100).any():
                    warnings.append(f'Column "{col}" may contain values > 100% - please verify format')
            except:
                pass
    
    return warnings

def validate_ad_unit_names(df: pd.DataFrame) -> List[str]:
    """
    Validate ad unit naming conventions
    
    Args:
        df: DataFrame with ad data
        
    Returns:
        List of validation warnings
    """
    warnings = []
    
    if 'Ad unit' not in df.columns:
        return warnings
    
    ad_units = df['Ad unit'].unique()
    
    # Check for empty or null ad unit names
    if df['Ad unit'].isnull().any() or (df['Ad unit'] == '').any():
        warnings.append('Some rows have empty ad unit names')
    
    # Check for very long ad unit names
    long_names = [name for name in ad_units if isinstance(name, str) and len(name) > 100]
    if long_names:
        warnings.append(f'Found {len(long_names)} ad units with very long names (>100 characters)')
    
    # Check for duplicate ad unit names (potential data quality issue)
    if len(ad_units) != len(df):
        warnings.append('Multiple rows found for same ad unit - ensure data is aggregated correctly')
    
    return warnings

def check_data_completeness(df: pd.DataFrame, config: Dict[str, Any]) -> Dict[str, Any]:
    """
    Check data completeness and quality
    
    Args:
        df: DataFrame with ad data
        config: System configuration
        
    Returns:
        Dictionary with completeness metrics
    """
    completeness = {
        'total_rows': len(df),
        'missing_data': {},
        'data_quality_score': 100.0,
        'issues': []
    }
    
    required_columns = config.get('required_columns', [])
    
    for col in required_columns:
        if col in df.columns:
            missing_count = df[col].isnull().sum()
            missing_percentage = (missing_count / len(df)) * 100
            
            completeness['missing_data'][col] = {
                'missing_count': int(missing_count),
                'missing_percentage': round(missing_percentage, 2)
            }
            
            if missing_percentage > 10:
                completeness['issues'].append(f'Column "{col}" has {missing_percentage:.1f}% missing data')
                completeness['data_quality_score'] -= missing_percentage * 0.5
    
    # Ensure score doesn't go below 0
    completeness['data_quality_score'] = max(0, completeness['data_quality_score'])
    
    return completeness