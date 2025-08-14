import pandas as pd
import os
import uuid
import json
from datetime import datetime
from typing import Dict, Any, Optional, List
from pathlib import Path
from werkzeug.datastructures import FileStorage
from loguru import logger

class FileProcessor:
    """Service for processing uploaded CSV files"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize file processor
        
        Args:
            config: System configuration
        """
        self.config = config
        self.data_dir = Path("data")
        self.uploads_dir = self.data_dir / "uploads"
        self.processed_dir = self.data_dir / "processed"
        
        # Create directories if they don't exist
        self.uploads_dir.mkdir(parents=True, exist_ok=True)
        self.processed_dir.mkdir(parents=True, exist_ok=True)
    
    def process_csv(self, file: FileStorage) -> Dict[str, Any]:
        """
        Process uploaded CSV file
        
        Args:
            file: Uploaded file object
            
        Returns:
            Dictionary with processing results
        """
        try:
            # Generate unique file ID
            file_id = str(uuid.uuid4())
            timestamp = datetime.now().isoformat()
            
            # Save original file
            original_filename = file.filename
            saved_path = self.uploads_dir / f"{file_id}_{original_filename}"
            file.save(str(saved_path))
            
            # Read and process CSV
            logger.info(f"Reading CSV file: {original_filename}")
            df = pd.read_csv(saved_path)
            
            # Clean and standardize data
            df_processed = self._clean_data(df)
            
            # Extract metadata
            metadata = self._extract_metadata(df_processed, file_id, original_filename, timestamp)
            
            # Save processed data
            processed_path = self.processed_dir / f"{file_id}_processed.csv"
            df_processed.to_csv(processed_path, index=False)
            
            # Save metadata
            metadata_path = self.processed_dir / f"{file_id}_metadata.json"
            with open(metadata_path, 'w') as f:
                json.dump(metadata, f, indent=2)
            
            logger.info(f"Successfully processed file {original_filename} with ID {file_id}")
            
            return {
                'success': True,
                'file_id': file_id,
                'records_count': len(df_processed),
                'date_range': metadata['date_range'],
                'columns_found': list(df_processed.columns),
                'metadata': metadata
            }
            
        except Exception as e:
            logger.error(f"Error processing CSV file: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
    
    def _clean_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Clean and standardize the data
        
        Args:
            df: Raw dataframe
            
        Returns:
            Cleaned dataframe
        """
        df_clean = df.copy()
        
        # Convert date column
        if 'Date' in df_clean.columns:
            df_clean['Date'] = pd.to_datetime(df_clean['Date'], errors='coerce')
        
        # Clean numeric columns
        numeric_columns = [
            'Total code served count',
            'Unfilled impressions', 
            'Total revenue',
            'Total CTR',
            'Total ad requests',
            'Total fill rate'
        ]
        
        for col in numeric_columns:
            if col in df_clean.columns:
                # Remove any non-numeric characters and convert
                if col in ['Total CTR', 'Total fill rate']:
                    # Handle percentage columns
                    df_clean[col] = pd.to_numeric(df_clean[col].astype(str).str.replace('%', ''), errors='coerce')
                else:
                    df_clean[col] = pd.to_numeric(df_clean[col], errors='coerce')
        
        # Handle currency columns
        if 'Total revenue' in df_clean.columns:
            # Remove currency symbols
            df_clean['Total revenue'] = df_clean['Total revenue'].astype(str).str.replace('[$,]', '', regex=True)
            df_clean['Total revenue'] = pd.to_numeric(df_clean['Total revenue'], errors='coerce')
        
        # Clean ad unit names
        if 'Ad unit' in df_clean.columns:
            df_clean['Ad unit'] = df_clean['Ad unit'].astype(str).str.strip()
        
        # Calculate derived metrics if not present
        df_clean = self._calculate_derived_metrics(df_clean)
        
        # Remove rows with critical missing data
        df_clean = df_clean.dropna(subset=['Ad unit', 'Date'])
        
        # Sort by date and ad unit
        df_clean = df_clean.sort_values(['Date', 'Ad unit'])
        
        return df_clean
    
    def _calculate_derived_metrics(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Calculate derived metrics
        
        Args:
            df: Dataframe with basic metrics
            
        Returns:
            Dataframe with additional calculated metrics
        """
        df_calc = df.copy()
        
        # Calculate CPM if revenue and impressions are available
        if 'Total revenue' in df_calc.columns and 'Total code served count' in df_calc.columns:
            impressions = df_calc['Total code served count']
            revenue = df_calc['Total revenue']
            df_calc['CPM'] = (revenue / impressions * 1000).round(2)
        
        # Calculate unfilled rate
        if 'Unfilled impressions' in df_calc.columns and 'Total ad requests' in df_calc.columns:
            df_calc['Unfilled rate'] = (df_calc['Unfilled impressions'] / df_calc['Total ad requests'] * 100).round(2)
        
        # Calculate revenue per ad unit
        if 'Total revenue' in df_calc.columns and 'Ad unit' in df_calc.columns:
            revenue_per_unit = df_calc.groupby('Ad unit')['Total revenue'].sum()
            df_calc['Ad unit total revenue'] = df_calc['Ad unit'].map(revenue_per_unit)
        
        return df_calc
    
    def _extract_metadata(self, df: pd.DataFrame, file_id: str, filename: str, timestamp: str) -> Dict[str, Any]:
        """
        Extract metadata from processed data
        
        Args:
            df: Processed dataframe
            file_id: Unique file identifier
            filename: Original filename
            timestamp: Processing timestamp
            
        Returns:
            Dictionary with metadata
        """
        metadata = {
            'file_id': file_id,
            'original_filename': filename,
            'processed_timestamp': timestamp,
            'records_count': len(df),
            'columns': list(df.columns),
            'date_range': {},
            'ad_units_count': 0,
            'data_summary': {}
        }
        
        # Extract date range
        if 'Date' in df.columns and not df['Date'].isna().all():
            min_date = df['Date'].min()
            max_date = df['Date'].max()
            metadata['date_range'] = {
                'start_date': min_date.isoformat() if pd.notna(min_date) else None,
                'end_date': max_date.isoformat() if pd.notna(max_date) else None,
                'days_span': (max_date - min_date).days if pd.notna(min_date) and pd.notna(max_date) else 0
            }
        
        # Count unique ad units
        if 'Ad unit' in df.columns:
            metadata['ad_units_count'] = df['Ad unit'].nunique()
        
        # Calculate summary statistics
        numeric_columns = df.select_dtypes(include=['number']).columns
        for col in numeric_columns:
            if not df[col].isna().all():
                metadata['data_summary'][col] = {
                    'min': float(df[col].min()),
                    'max': float(df[col].max()),
                    'mean': float(df[col].mean()),
                    'sum': float(df[col].sum()) if col in ['Total revenue', 'Total code served count'] else None
                }
        
        return metadata
    
    def get_processed_data(self, file_id: str) -> Optional[pd.DataFrame]:
        """
        Retrieve processed data by file ID
        
        Args:
            file_id: File identifier
            
        Returns:
            Processed dataframe or None if not found
        """
        try:
            processed_path = self.processed_dir / f"{file_id}_processed.csv"
            if processed_path.exists():
                return pd.read_csv(processed_path, parse_dates=['Date'])
            return None
        except Exception as e:
            logger.error(f"Error loading processed data for {file_id}: {str(e)}")
            return None
    
    def get_metadata(self, file_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve metadata by file ID
        
        Args:
            file_id: File identifier
            
        Returns:
            Metadata dictionary or None if not found
        """
        try:
            metadata_path = self.processed_dir / f"{file_id}_metadata.json"
            if metadata_path.exists():
                with open(metadata_path, 'r') as f:
                    return json.load(f)
            return None
        except Exception as e:
            logger.error(f"Error loading metadata for {file_id}: {str(e)}")
            return None
    
    def list_processed_files(self) -> List[Dict[str, Any]]:
        """
        List all processed files
        
        Returns:
            List of file information dictionaries
        """
        files = []
        for metadata_file in self.processed_dir.glob("*_metadata.json"):
            try:
                with open(metadata_file, 'r') as f:
                    metadata = json.load(f)
                    files.append({
                        'file_id': metadata['file_id'],
                        'filename': metadata['original_filename'],
                        'processed_timestamp': metadata['processed_timestamp'],
                        'records_count': metadata['records_count'],
                        'date_range': metadata['date_range']
                    })
            except Exception as e:
                logger.error(f"Error reading metadata file {metadata_file}: {str(e)}")
                continue
        
        # Sort by processed timestamp (newest first)
        files.sort(key=lambda x: x['processed_timestamp'], reverse=True)
        return files
    
    def delete_processed_file(self, file_id: str) -> bool:
        """
        Delete processed file and metadata
        
        Args:
            file_id: File identifier
            
        Returns:
            True if deletion successful
        """
        try:
            # Delete processed data file
            processed_path = self.processed_dir / f"{file_id}_processed.csv"
            if processed_path.exists():
                processed_path.unlink()
            
            # Delete metadata file
            metadata_path = self.processed_dir / f"{file_id}_metadata.json"
            if metadata_path.exists():
                metadata_path.unlink()
            
            # Delete original upload if exists
            for upload_file in self.uploads_dir.glob(f"{file_id}_*"):
                upload_file.unlink()
            
            logger.info(f"Successfully deleted files for ID: {file_id}")
            return True
            
        except Exception as e:
            logger.error(f"Error deleting files for {file_id}: {str(e)}")
            return False