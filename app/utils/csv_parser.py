import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
import logging
from datetime import datetime
import re

logger = logging.getLogger(__name__)

class CSVParser:
    """Parser for Google Ad Manager CSV reports."""
    
    # Expected column mappings for Google Ad Manager
    EXPECTED_COLUMNS = {
        'ad_unit': ['Ad unit', 'Ad unit name', 'Ad unit ID'],
        'date': ['Date', 'Date range', 'Start date'],
        'impressions': ['Total code served count', 'Impressions', 'Total impressions'],
        'unfilled_impressions': ['Unfilled impressions', 'Unfilled', 'Unfilled count'],
        'revenue': ['Total revenue', 'Revenue', 'Total revenue (US$)', 'Revenue (US$)'],
        'ctr': ['Total CTR', 'CTR', 'Click-through rate'],
        'ad_requests': ['Total ad requests', 'Ad requests', 'Requests'],
        'fill_rate': ['Total fill rate', 'Fill rate', 'Fill rate %'],
        'cpm': ['CPM', 'Cost per thousand impressions'],
        'cpc': ['CPC', 'Cost per click'],
        'viewability': ['Viewability', 'Viewability %', 'Viewable impressions %']
    }
    
    def __init__(self):
        self.column_mapping = {}
        self.required_columns = ['ad_unit', 'date', 'impressions', 'revenue', 'ctr', 'ad_requests', 'fill_rate']
    
    def parse_file(self, file_path: str) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """
        Parse CSV file and return cleaned DataFrame with metadata.
        
        Args:
            file_path: Path to the CSV file
            
        Returns:
            Tuple of (DataFrame, metadata_dict)
        """
        try:
            # Read CSV file
            df = pd.read_csv(file_path)
            
            # Detect and map columns
            self._detect_columns(df)
            
            # Validate required columns
            missing_columns = self._validate_columns()
            if missing_columns:
                raise ValueError(f"Missing required columns: {missing_columns}")
            
            # Clean and standardize data
            cleaned_df = self._clean_data(df)
            
            # Generate metadata
            metadata = self._generate_metadata(cleaned_df)
            
            return cleaned_df, metadata
            
        except Exception as e:
            logger.error(f"Error parsing CSV file: {str(e)}")
            raise
    
    def _detect_columns(self, df: pd.DataFrame) -> None:
        """Detect and map columns based on expected patterns."""
        df_columns = [col.lower().strip() for col in df.columns]
        
        for standard_name, possible_names in self.EXPECTED_COLUMNS.items():
            for possible_name in possible_names:
                possible_name_lower = possible_name.lower().strip()
                if possible_name_lower in df_columns:
                    # Find exact match
                    for col in df.columns:
                        if col.lower().strip() == possible_name_lower:
                            self.column_mapping[standard_name] = col
                            break
                    break
    
    def _validate_columns(self) -> List[str]:
        """Validate that all required columns are present."""
        missing = []
        for required in self.required_columns:
            if required not in self.column_mapping:
                missing.append(required)
        return missing
    
    def _clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and standardize the data."""
        # Create a copy with standardized column names
        cleaned_df = df.copy()
        
        # Rename columns to standard names
        for standard_name, original_name in self.column_mapping.items():
            if original_name in cleaned_df.columns:
                cleaned_df[standard_name] = cleaned_df[original_name]
        
        # Keep only the columns we need
        columns_to_keep = list(self.column_mapping.keys())
        cleaned_df = cleaned_df[columns_to_keep]
        
        # Clean data types
        cleaned_df = self._clean_data_types(cleaned_df)
        
        # Remove rows with missing critical data
        cleaned_df = cleaned_df.dropna(subset=['ad_unit', 'date', 'impressions', 'revenue'])
        
        # Remove rows with zero or negative values for critical metrics
        cleaned_df = cleaned_df[
            (cleaned_df['impressions'] > 0) & 
            (cleaned_df['revenue'] >= 0) &
            (cleaned_df['ctr'] >= 0) &
            (cleaned_df['fill_rate'] >= 0)
        ]
        
        return cleaned_df
    
    def _clean_data_types(self, df: pd.DataFrame) -> pd.DataFrame:
        """Clean and convert data types."""
        # Convert date column
        df['date'] = pd.to_datetime(df['date'], errors='coerce')
        
        # Convert numeric columns
        numeric_columns = ['impressions', 'unfilled_impressions', 'revenue', 'ctr', 
                          'ad_requests', 'fill_rate', 'cpm', 'cpc', 'viewability']
        
        for col in numeric_columns:
            if col in df.columns:
                # Remove currency symbols and commas
                if col == 'revenue':
                    df[col] = df[col].astype(str).str.replace(r'[$,]', '', regex=True)
                
                # Convert to numeric, coercing errors to NaN
                df[col] = pd.to_numeric(df[col], errors='coerce')
                
                # Convert percentages to decimals
                if col in ['ctr', 'fill_rate', 'viewability']:
                    # Check if values are already in decimal form
                    if df[col].max() > 1:
                        df[col] = df[col] / 100
        
        return df
    
    def _generate_metadata(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Generate metadata about the parsed data."""
        return {
            'total_rows': len(df),
            'date_range': {
                'start': df['date'].min().isoformat() if not df['date'].empty else None,
                'end': df['date'].max().isoformat() if not df['date'].empty else None
            },
            'ad_units_count': df['ad_unit'].nunique(),
            'total_impressions': int(df['impressions'].sum()),
            'total_revenue': float(df['revenue'].sum()),
            'average_ctr': float(df['ctr'].mean()),
            'average_fill_rate': float(df['fill_rate'].mean()),
            'columns_mapped': self.column_mapping,
            'parsing_timestamp': datetime.now().isoformat()
        }
    
    def get_sample_data(self, df: pd.DataFrame, n: int = 5) -> List[Dict[str, Any]]:
        """Get sample data for validation."""
        sample = df.head(n)
        return sample.to_dict('records')