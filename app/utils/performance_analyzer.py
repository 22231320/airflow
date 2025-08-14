import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional, Tuple
import logging
from datetime import datetime, timedelta
from scipy import stats
import warnings
warnings.filterwarnings('ignore')

logger = logging.getLogger(__name__)

class PerformanceAnalyzer:
    """Analyzer for ad performance data to detect issues and trends."""
    
    def __init__(self):
        # Alert thresholds
        self.thresholds = {
            'revenue_drop': {
                'critical': -30,
                'high': -20,
                'medium': -10,
                'low': -5
            },
            'fill_rate_drop': {
                'critical': -15,
                'high': -10,
                'medium': -5,
                'low': -2
            },
            'ctr_drop': {
                'critical': -25,
                'high': -15,
                'medium': -10,
                'low': -5
            },
            'impression_drop': {
                'critical': -40,
                'high': -25,
                'medium': -20,
                'low': -10
            },
            'unfilled_spike': {
                'critical': 50,
                'high': 25,
                'medium': 15,
                'low': 10
            }
        }
    
    def analyze_performance(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Perform comprehensive performance analysis.
        
        Args:
            df: Cleaned DataFrame with performance data
            
        Returns:
            Dictionary containing analysis results
        """
        try:
            results = {
                'performance_drops': self._detect_performance_drops(df),
                'performance_increases': self._detect_performance_increases(df),
                'anomalies': self._detect_anomalies(df),
                'trends': self._analyze_trends(df),
                'top_performers': self._identify_top_performers(df),
                'bottom_performers': self._identify_bottom_performers(df),
                'performance_score': self._calculate_performance_score(df),
                'correlations': self._analyze_correlations(df)
            }
            
            return results
            
        except Exception as e:
            logger.error(f"Error in performance analysis: {str(e)}")
            raise
    
    def _detect_performance_drops(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Detect performance drops across different metrics."""
        drops = []
        
        # Group by ad unit and analyze time series
        for ad_unit in df['ad_unit'].unique():
            unit_data = df[df['ad_unit'] == ad_unit].sort_values('date')
            
            if len(unit_data) < 2:
                continue
            
            # Calculate day-over-day changes
            for i in range(1, len(unit_data)):
                current = unit_data.iloc[i]
                previous = unit_data.iloc[i-1]
                
                # Calculate percentage changes
                revenue_change = self._calculate_percentage_change(
                    previous['revenue'], current['revenue']
                )
                fill_rate_change = self._calculate_percentage_change(
                    previous['fill_rate'], current['fill_rate']
                )
                ctr_change = self._calculate_percentage_change(
                    previous['ctr'], current['ctr']
                )
                impression_change = self._calculate_percentage_change(
                    previous['impressions'], current['impressions']
                )
                
                # Check for significant drops
                if revenue_change < -5:
                    severity = self._get_severity_level('revenue_drop', revenue_change)
                    drops.append({
                        'ad_unit': ad_unit,
                        'metric': 'revenue',
                        'current_value': current['revenue'],
                        'previous_value': previous['revenue'],
                        'change_percentage': revenue_change,
                        'severity': severity,
                        'date': current['date'],
                        'message': f"Revenue dropped {abs(revenue_change):.1f}% from ${previous['revenue']:.2f} to ${current['revenue']:.2f}"
                    })
                
                if fill_rate_change < -2:
                    severity = self._get_severity_level('fill_rate_drop', fill_rate_change)
                    drops.append({
                        'ad_unit': ad_unit,
                        'metric': 'fill_rate',
                        'current_value': current['fill_rate'],
                        'previous_value': previous['fill_rate'],
                        'change_percentage': fill_rate_change,
                        'severity': severity,
                        'date': current['date'],
                        'message': f"Fill rate dropped {abs(fill_rate_change):.1f}% from {previous['fill_rate']:.2%} to {current['fill_rate']:.2%}"
                    })
                
                if ctr_change < -5:
                    severity = self._get_severity_level('ctr_drop', ctr_change)
                    drops.append({
                        'ad_unit': ad_unit,
                        'metric': 'ctr',
                        'current_value': current['ctr'],
                        'previous_value': previous['ctr'],
                        'change_percentage': ctr_change,
                        'severity': severity,
                        'date': current['date'],
                        'message': f"CTR dropped {abs(ctr_change):.1f}% from {previous['ctr']:.2%} to {current['ctr']:.2%}"
                    })
        
        return drops
    
    def _detect_performance_increases(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Detect performance improvements."""
        increases = []
        
        for ad_unit in df['ad_unit'].unique():
            unit_data = df[df['ad_unit'] == ad_unit].sort_values('date')
            
            if len(unit_data) < 2:
                continue
            
            for i in range(1, len(unit_data)):
                current = unit_data.iloc[i]
                previous = unit_data.iloc[i-1]
                
                # Calculate percentage changes
                revenue_change = self._calculate_percentage_change(
                    previous['revenue'], current['revenue']
                )
                fill_rate_change = self._calculate_percentage_change(
                    previous['fill_rate'], current['fill_rate']
                )
                ctr_change = self._calculate_percentage_change(
                    previous['ctr'], current['ctr']
                )
                
                # Check for significant improvements
                if revenue_change > 15:
                    increases.append({
                        'ad_unit': ad_unit,
                        'metric': 'revenue',
                        'current_value': current['revenue'],
                        'previous_value': previous['revenue'],
                        'change_percentage': revenue_change,
                        'date': current['date'],
                        'message': f"Revenue increased {revenue_change:.1f}% from ${previous['revenue']:.2f} to ${current['revenue']:.2f}"
                    })
                
                if fill_rate_change > 5:
                    increases.append({
                        'ad_unit': ad_unit,
                        'metric': 'fill_rate',
                        'current_value': current['fill_rate'],
                        'previous_value': previous['fill_rate'],
                        'change_percentage': fill_rate_change,
                        'date': current['date'],
                        'message': f"Fill rate improved {fill_rate_change:.1f}% from {previous['fill_rate']:.2%} to {current['fill_rate']:.2%}"
                    })
        
        return increases
    
    def _detect_anomalies(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Detect statistical anomalies in the data."""
        anomalies = []
        
        for ad_unit in df['ad_unit'].unique():
            unit_data = df[df['ad_unit'] == ad_unit]
            
            if len(unit_data) < 3:
                continue
            
            # Detect outliers using Z-score method
            for metric in ['revenue', 'impressions', 'ctr', 'fill_rate']:
                if metric in unit_data.columns:
                    values = unit_data[metric].dropna()
                    if len(values) > 2:
                        z_scores = np.abs(stats.zscore(values))
                        outlier_indices = np.where(z_scores > 2.5)[0]
                        
                        for idx in outlier_indices:
                            anomalies.append({
                                'ad_unit': ad_unit,
                                'metric': metric,
                                'value': values.iloc[idx],
                                'date': unit_data.iloc[idx]['date'],
                                'z_score': z_scores[idx],
                                'message': f"Anomalous {metric}: {values.iloc[idx]:.2f} (Z-score: {z_scores[idx]:.2f})"
                            })
        
        return anomalies
    
    def _analyze_trends(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze overall trends in the data."""
        trends = {}
        
        # Overall trends
        for metric in ['revenue', 'impressions', 'ctr', 'fill_rate']:
            if metric in df.columns:
                metric_data = df.groupby('date')[metric].mean().sort_index()
                if len(metric_data) > 1:
                    # Calculate trend direction
                    trend_direction = 'increasing' if metric_data.iloc[-1] > metric_data.iloc[0] else 'decreasing'
                    trend_strength = abs(metric_data.iloc[-1] - metric_data.iloc[0]) / metric_data.iloc[0] * 100
                    
                    trends[metric] = {
                        'direction': trend_direction,
                        'strength': trend_strength,
                        'start_value': metric_data.iloc[0],
                        'end_value': metric_data.iloc[-1],
                        'change_percentage': trend_strength
                    }
        
        return trends
    
    def _identify_top_performers(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Identify top performing ad units."""
        # Calculate average performance per ad unit
        unit_performance = df.groupby('ad_unit').agg({
            'revenue': 'mean',
            'impressions': 'mean',
            'ctr': 'mean',
            'fill_rate': 'mean'
        }).reset_index()
        
        # Sort by revenue and get top 10
        top_performers = unit_performance.nlargest(10, 'revenue')
        
        return top_performers.to_dict('records')
    
    def _identify_bottom_performers(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Identify underperforming ad units."""
        # Calculate average performance per ad unit
        unit_performance = df.groupby('ad_unit').agg({
            'revenue': 'mean',
            'impressions': 'mean',
            'ctr': 'mean',
            'fill_rate': 'mean'
        }).reset_index()
        
        # Sort by revenue and get bottom 10
        bottom_performers = unit_performance.nsmallest(10, 'revenue')
        
        return bottom_performers.to_dict('records')
    
    def _calculate_performance_score(self, df: pd.DataFrame) -> float:
        """Calculate overall performance health score (0-100)."""
        try:
            # Calculate various performance indicators
            avg_fill_rate = df['fill_rate'].mean()
            avg_ctr = df['ctr'].mean()
            revenue_efficiency = df['revenue'].sum() / df['impressions'].sum() if df['impressions'].sum() > 0 else 0
            
            # Normalize and weight the scores
            fill_rate_score = min(avg_fill_rate * 100, 100)  # Max 100
            ctr_score = min(avg_ctr * 1000, 100)  # Max 100 (assuming CTR is in decimal)
            revenue_score = min(revenue_efficiency * 10000, 100)  # Max 100
            
            # Weighted average
            performance_score = (fill_rate_score * 0.4 + ctr_score * 0.3 + revenue_score * 0.3)
            
            return round(performance_score, 1)
            
        except Exception as e:
            logger.error(f"Error calculating performance score: {str(e)}")
            return 50.0  # Default score
    
    def _analyze_correlations(self, df: pd.DataFrame) -> Dict[str, float]:
        """Analyze correlations between different metrics."""
        correlations = {}
        
        try:
            numeric_columns = ['revenue', 'impressions', 'ctr', 'fill_rate', 'ad_requests']
            available_columns = [col for col in numeric_columns if col in df.columns]
            
            if len(available_columns) > 1:
                corr_matrix = df[available_columns].corr()
                
                # Get key correlations
                if 'revenue' in available_columns:
                    for col in available_columns:
                        if col != 'revenue':
                            correlations[f'revenue_vs_{col}'] = round(corr_matrix.loc['revenue', col], 3)
                
                if 'fill_rate' in available_columns and 'revenue' in available_columns:
                    correlations['fill_rate_vs_revenue'] = round(corr_matrix.loc['fill_rate', 'revenue'], 3)
        
        except Exception as e:
            logger.error(f"Error analyzing correlations: {str(e)}")
        
        return correlations
    
    def _calculate_percentage_change(self, old_value: float, new_value: float) -> float:
        """Calculate percentage change between two values."""
        if old_value == 0:
            return 100 if new_value > 0 else 0
        return ((new_value - old_value) / old_value) * 100
    
    def _get_severity_level(self, metric_type: str, change_percentage: float) -> str:
        """Get severity level based on change percentage."""
        thresholds = self.thresholds.get(metric_type, {})
        
        if change_percentage <= thresholds.get('critical', -999):
            return 'critical'
        elif change_percentage <= thresholds.get('high', -999):
            return 'high'
        elif change_percentage <= thresholds.get('medium', -999):
            return 'medium'
        else:
            return 'low'