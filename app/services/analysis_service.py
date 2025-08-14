import os
import uuid
from typing import Dict, Any, Optional
from datetime import datetime
import logging
import pandas as pd

from app.utils.csv_parser import CSVParser
from app.utils.performance_analyzer import PerformanceAnalyzer
from app.utils.alert_generator import AlertGenerator
from app.utils.recommendation_engine import RecommendationEngine
from app.models.analysis_result import AnalysisResult

logger = logging.getLogger(__name__)

class AnalysisService:
    """Main service for orchestrating ad performance analysis."""
    
    def __init__(self):
        self.csv_parser = CSVParser()
        self.performance_analyzer = PerformanceAnalyzer()
        self.alert_generator = AlertGenerator()
        self.recommendation_engine = RecommendationEngine()
    
    def analyze_file(self, file_path: str) -> AnalysisResult:
        """
        Perform complete analysis of uploaded CSV file.
        
        Args:
            file_path: Path to the uploaded CSV file
            
        Returns:
            AnalysisResult object with complete analysis
        """
        try:
            logger.info(f"Starting analysis of file: {file_path}")
            
            # Step 1: Parse and validate CSV
            logger.info("Parsing CSV file...")
            df, metadata = self.csv_parser.parse_file(file_path)
            
            if df.empty:
                raise ValueError("No valid data found in CSV file")
            
            logger.info(f"CSV parsed successfully. Found {len(df)} rows of data.")
            
            # Step 2: Perform performance analysis
            logger.info("Performing performance analysis...")
            analysis_results = self.performance_analyzer.analyze_performance(df)
            
            # Step 3: Generate alerts
            logger.info("Generating alerts...")
            alerts = self.alert_generator.generate_alerts(analysis_results)
            
            # Step 4: Generate recommendations
            logger.info("Generating recommendations...")
            recommendations = self.recommendation_engine.generate_recommendations(
                analysis_results, alerts
            )
            
            # Step 5: Create analysis result
            logger.info("Creating analysis result...")
            analysis_result = self._create_analysis_result(
                df, metadata, analysis_results, alerts, recommendations
            )
            
            logger.info("Analysis completed successfully")
            return analysis_result
            
        except Exception as e:
            logger.error(f"Error in analysis service: {str(e)}")
            raise
    
    def _create_analysis_result(
        self, 
        df: pd.DataFrame, 
        metadata: Dict[str, Any], 
        analysis_results: Dict[str, Any], 
        alerts: list, 
        recommendations: list
    ) -> AnalysisResult:
        """Create the final analysis result object."""
        
        # Prepare data summary
        data_summary = {
            'total_rows': len(df),
            'ad_units_count': df['ad_unit'].nunique(),
            'date_range': metadata.get('date_range', {}),
            'total_impressions': int(df['impressions'].sum()),
            'total_revenue': float(df['revenue'].sum()),
            'average_ctr': float(df['ctr'].mean()),
            'average_fill_rate': float(df['fill_rate'].mean()),
            'parsing_timestamp': metadata.get('parsing_timestamp', datetime.now().isoformat())
        }
        
        # Prepare top and bottom performers
        top_performers = analysis_results.get('top_performers', [])
        bottom_performers = analysis_results.get('bottom_performers', [])
        
        # Prepare trends
        trends = analysis_results.get('trends', {})
        
        # Prepare anomalies
        anomalies = analysis_results.get('anomalies', [])
        
        # Create analysis result
        analysis_result = AnalysisResult(
            analysis_id=str(uuid.uuid4()),
            upload_timestamp=datetime.now(),
            data_summary=data_summary,
            alerts=alerts,
            recommendations=recommendations,
            performance_score=analysis_results.get('performance_score', 50.0),
            top_performers=top_performers,
            bottom_performers=bottom_performers,
            trends=trends,
            anomalies=anomalies
        )
        
        return analysis_result
    
    def get_analysis_summary(self, analysis_result: AnalysisResult) -> Dict[str, Any]:
        """Get a summary of the analysis results."""
        try:
            # Get alert summary
            alert_summary = self.alert_generator.get_alert_summary(analysis_result.alerts)
            
            # Get recommendation summary
            recommendation_summary = self.recommendation_engine.get_recommendation_summary(
                analysis_result.recommendations
            )
            
            # Create overall summary
            summary = {
                'analysis_id': analysis_result.analysis_id,
                'upload_timestamp': analysis_result.upload_timestamp.isoformat(),
                'performance_score': analysis_result.performance_score,
                'data_summary': analysis_result.data_summary,
                'alerts': alert_summary,
                'recommendations': recommendation_summary,
                'trends': analysis_result.trends,
                'top_performers_count': len(analysis_result.top_performers),
                'bottom_performers_count': len(analysis_result.bottom_performers),
                'anomalies_count': len(analysis_result.anomalies)
            }
            
            return summary
            
        except Exception as e:
            logger.error(f"Error getting analysis summary: {str(e)}")
            raise
    
    def export_analysis(self, analysis_result: AnalysisResult, format: str = 'json') -> str:
        """
        Export analysis results in specified format.
        
        Args:
            analysis_result: The analysis result to export
            format: Export format ('json', 'csv', 'excel')
            
        Returns:
            Path to exported file
        """
        try:
            export_dir = 'data/exports'
            os.makedirs(export_dir, exist_ok=True)
            
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"analysis_export_{timestamp}"
            
            if format == 'json':
                file_path = os.path.join(export_dir, f"{filename}.json")
                self._export_to_json(analysis_result, file_path)
            elif format == 'csv':
                file_path = os.path.join(export_dir, f"{filename}.csv")
                self._export_to_csv(analysis_result, file_path)
            elif format == 'excel':
                file_path = os.path.join(export_dir, f"{filename}.xlsx")
                self._export_to_excel(analysis_result, file_path)
            else:
                raise ValueError(f"Unsupported export format: {format}")
            
            logger.info(f"Analysis exported to: {file_path}")
            return file_path
            
        except Exception as e:
            logger.error(f"Error exporting analysis: {str(e)}")
            raise
    
    def _export_to_json(self, analysis_result: AnalysisResult, file_path: str):
        """Export analysis result to JSON format."""
        import json
        
        with open(file_path, 'w') as f:
            json.dump(analysis_result.to_dict(), f, indent=2)
    
    def _export_to_csv(self, analysis_result: AnalysisResult, file_path: str):
        """Export analysis result to CSV format."""
        # Export alerts
        alerts_df = pd.DataFrame([alert.to_dict() for alert in analysis_result.alerts])
        if not alerts_df.empty:
            alerts_df.to_csv(file_path.replace('.csv', '_alerts.csv'), index=False)
        
        # Export recommendations
        recs_df = pd.DataFrame([rec.to_dict() for rec in analysis_result.recommendations])
        if not recs_df.empty:
            recs_df.to_csv(file_path.replace('.csv', '_recommendations.csv'), index=False)
        
        # Export summary
        summary_df = pd.DataFrame([self.get_analysis_summary(analysis_result)])
        summary_df.to_csv(file_path, index=False)
    
    def _export_to_excel(self, analysis_result: AnalysisResult, file_path: str):
        """Export analysis result to Excel format."""
        with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
            # Summary sheet
            summary = self.get_analysis_summary(analysis_result)
            summary_df = pd.DataFrame([summary])
            summary_df.to_excel(writer, sheet_name='Summary', index=False)
            
            # Alerts sheet
            if analysis_result.alerts:
                alerts_df = pd.DataFrame([alert.to_dict() for alert in analysis_result.alerts])
                alerts_df.to_excel(writer, sheet_name='Alerts', index=False)
            
            # Recommendations sheet
            if analysis_result.recommendations:
                recs_df = pd.DataFrame([rec.to_dict() for rec in analysis_result.recommendations])
                recs_df.to_excel(writer, sheet_name='Recommendations', index=False)
            
            # Top performers sheet
            if analysis_result.top_performers:
                top_df = pd.DataFrame(analysis_result.top_performers)
                top_df.to_excel(writer, sheet_name='Top Performers', index=False)
            
            # Bottom performers sheet
            if analysis_result.bottom_performers:
                bottom_df = pd.DataFrame(analysis_result.bottom_performers)
                bottom_df.to_excel(writer, sheet_name='Bottom Performers', index=False)