import pandas as pd
import numpy as np
from typing import Dict, Any, List, Tuple, Optional
from datetime import datetime, timedelta
from scipy import stats
from sklearn.ensemble import IsolationForest
from loguru import logger

class PerformanceAnalyzer:
    """Service for analyzing ad performance data"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize performance analyzer
        
        Args:
            config: System configuration
        """
        self.config = config
        self.alert_thresholds = config.get('alert_thresholds', {})
        self.growth_thresholds = config.get('growth_thresholds', {})
        self.dashboard_config = config.get('dashboard', {})
    
    def analyze(self, df: pd.DataFrame, params: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Perform comprehensive performance analysis
        
        Args:
            df: Processed ad performance data
            params: Analysis parameters
            
        Returns:
            Complete analysis results
        """
        if params is None:
            params = {}
        
        logger.info("Starting comprehensive performance analysis")
        
        results = {
            'summary': self._calculate_summary_metrics(df),
            'performance_drops': self._detect_performance_drops(df),
            'performance_increases': self._detect_performance_increases(df),
            'anomalies': self._detect_anomalies(df),
            'trends': self._analyze_trends(df),
            'top_performers': self._identify_top_performers(df),
            'underperformers': self._identify_underperformers(df),
            'health_score': self._calculate_health_score(df),
            'correlations': self._analyze_correlations(df),
            'forecasts': self._generate_forecasts(df),
            'analysis_timestamp': datetime.now().isoformat()
        }
        
        logger.info("Performance analysis completed")
        return results
    
    def _calculate_summary_metrics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate overall summary metrics"""
        summary = {
            'total_revenue': float(df['Total revenue'].sum()) if 'Total revenue' in df.columns else 0,
            'total_impressions': float(df['Total code served count'].sum()) if 'Total code served count' in df.columns else 0,
            'average_ctr': float(df['Total CTR'].mean()) if 'Total CTR' in df.columns else 0,
            'average_fill_rate': float(df['Total fill rate'].mean()) if 'Total fill rate' in df.columns else 0,
            'total_ad_units': int(df['Ad unit'].nunique()) if 'Ad unit' in df.columns else 0,
            'date_range_days': 0,
            'average_cpm': 0
        }
        
        # Calculate date range
        if 'Date' in df.columns and not df['Date'].isna().all():
            date_range = (df['Date'].max() - df['Date'].min()).days
            summary['date_range_days'] = int(date_range)
        
        # Calculate average CPM
        if 'Total revenue' in df.columns and 'Total code served count' in df.columns:
            total_impressions = df['Total code served count'].sum()
            if total_impressions > 0:
                summary['average_cpm'] = float((summary['total_revenue'] / total_impressions * 1000))
        
        return summary
    
    def _detect_performance_drops(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Detect significant performance drops"""
        drops = []
        
        if 'Date' not in df.columns or len(df) < 2:
            return drops
        
        # Group by ad unit and analyze day-over-day changes
        for ad_unit in df['Ad unit'].unique():
            unit_data = df[df['Ad unit'] == ad_unit].sort_values('Date')
            
            if len(unit_data) < 2:
                continue
            
            # Calculate day-over-day changes for key metrics
            metrics_to_check = {
                'Total revenue': 'revenue_drop',
                'Total fill rate': 'fill_rate_drop', 
                'Total CTR': 'ctr_drop',
                'Total code served count': 'impression_drop'
            }
            
            for metric, alert_type in metrics_to_check.items():
                if metric not in unit_data.columns:
                    continue
                
                # Calculate percentage changes
                changes = unit_data[metric].pct_change() * 100
                
                # Find significant drops
                for i, change in enumerate(changes):
                    if pd.isna(change):
                        continue
                    
                    severity = self._get_drop_severity(change, alert_type)
                    if severity:
                        current_date = unit_data.iloc[i]['Date']
                        previous_date = unit_data.iloc[i-1]['Date'] if i > 0 else current_date
                        
                        drops.append({
                            'ad_unit': ad_unit,
                            'metric': metric,
                            'date': current_date.isoformat(),
                            'previous_date': previous_date.isoformat(),
                            'change_percentage': float(change),
                            'current_value': float(unit_data.iloc[i][metric]),
                            'previous_value': float(unit_data.iloc[i-1][metric]) if i > 0 else 0,
                            'severity': severity,
                            'alert_type': alert_type
                        })
        
        # Sort by severity and change magnitude
        drops.sort(key=lambda x: (self._severity_order(x['severity']), abs(x['change_percentage'])), reverse=True)
        return drops
    
    def _detect_performance_increases(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Detect significant performance increases"""
        increases = []
        
        if 'Date' not in df.columns or len(df) < 2:
            return increases
        
        for ad_unit in df['Ad unit'].unique():
            unit_data = df[df['Ad unit'] == ad_unit].sort_values('Date')
            
            if len(unit_data) < 2:
                continue
            
            # Check for revenue increases
            if 'Total revenue' in unit_data.columns:
                revenue_changes = unit_data['Total revenue'].pct_change() * 100
                
                for i, change in enumerate(revenue_changes):
                    if pd.isna(change):
                        continue
                    
                    if change >= self.growth_thresholds.get('revenue_increase_medium', 10):
                        current_date = unit_data.iloc[i]['Date']
                        severity = 'high' if change >= self.growth_thresholds.get('revenue_increase_high', 15) else 'medium'
                        
                        increases.append({
                            'ad_unit': ad_unit,
                            'metric': 'Total revenue',
                            'date': current_date.isoformat(),
                            'change_percentage': float(change),
                            'current_value': float(unit_data.iloc[i]['Total revenue']),
                            'previous_value': float(unit_data.iloc[i-1]['Total revenue']) if i > 0 else 0,
                            'severity': severity,
                            'type': 'revenue_increase'
                        })
        
        increases.sort(key=lambda x: abs(x['change_percentage']), reverse=True)
        return increases
    
    def _detect_anomalies(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Detect anomalies using statistical methods"""
        anomalies = []
        
        # Numeric columns to analyze for anomalies
        numeric_columns = [
            'Total revenue', 'Total code served count', 'Total CTR', 'Total fill rate'
        ]
        
        for column in numeric_columns:
            if column not in df.columns:
                continue
            
            # Remove null values
            values = df[column].dropna()
            if len(values) < 10:  # Need sufficient data for anomaly detection
                continue
            
            # Use Isolation Forest for anomaly detection
            try:
                isolation_forest = IsolationForest(contamination=0.1, random_state=42)
                outliers = isolation_forest.fit_predict(values.values.reshape(-1, 1))
                
                # Also use statistical outliers (Z-score > 3)
                z_scores = np.abs(stats.zscore(values))
                statistical_outliers = z_scores > 3
                
                # Combine both methods
                for i, (is_outlier_if, is_outlier_stat) in enumerate(zip(outliers, statistical_outliers)):
                    if is_outlier_if == -1 or is_outlier_stat:
                        row_index = values.index[i]
                        anomaly_row = df.loc[row_index]
                        
                        # Handle both Series and numpy array cases
                        if hasattr(values, 'iloc'):
                            value = float(values.iloc[i])
                        else:
                            value = float(values[i])
                        
                        if hasattr(z_scores, 'iloc'):
                            z_score = float(z_scores.iloc[i]) if not np.isnan(z_scores.iloc[i]) else 0
                        else:
                            z_score = float(z_scores[i]) if not np.isnan(z_scores[i]) else 0
                        
                        anomalies.append({
                            'ad_unit': str(anomaly_row.get('Ad unit', 'Unknown')),
                            'date': anomaly_row.get('Date', '').isoformat() if pd.notna(anomaly_row.get('Date')) else '',
                            'metric': column,
                            'value': value,
                            'z_score': z_score,
                            'median': float(values.median()),
                            'mean': float(values.mean()),
                            'std': float(values.std()),
                            'severity': 'high' if z_score > 4 else 'medium',
                            'type': 'statistical_anomaly'
                        })
            except Exception as e:
                logger.warning(f"Error detecting anomalies for {column}: {str(e)}")
                continue
        
        # Sort by severity and z-score
        anomalies.sort(key=lambda x: (self._severity_order(x['severity']), x['z_score']), reverse=True)
        return anomalies[:50]  # Limit to top 50 anomalies
    
    def _analyze_trends(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze trends over time"""
        trends = {
            'revenue_trend': {},
            'fill_rate_trend': {},
            'ctr_trend': {},
            'impression_trend': {}
        }
        
        if 'Date' not in df.columns:
            return trends
        
        # Group by date and calculate daily totals
        daily_data = df.groupby('Date').agg({
            'Total revenue': 'sum',
            'Total fill rate': 'mean',
            'Total CTR': 'mean',
            'Total code served count': 'sum'
        }).reset_index()
        
        # Calculate trends for each metric
        trend_metrics = {
            'revenue_trend': 'Total revenue',
            'fill_rate_trend': 'Total fill rate',
            'ctr_trend': 'Total CTR',
            'impression_trend': 'Total code served count'
        }
        
        for trend_key, metric in trend_metrics.items():
            if metric in daily_data.columns and len(daily_data) > 1:
                values = daily_data[metric].dropna()
                if len(values) >= 2:
                    # Calculate linear trend
                    x = np.arange(len(values))
                    slope, intercept, r_value, p_value, std_err = stats.linregress(x, values)
                    
                    trends[trend_key] = {
                        'slope': float(slope),
                        'r_squared': float(r_value ** 2),
                        'p_value': float(p_value),
                        'trend_direction': 'increasing' if slope > 0 else 'decreasing',
                        'significance': 'significant' if p_value < 0.05 else 'not_significant',
                        'start_value': float(values.iloc[0]),
                        'end_value': float(values.iloc[-1]),
                        'total_change_percentage': float(((values.iloc[-1] - values.iloc[0]) / values.iloc[0] * 100)) if values.iloc[0] != 0 else 0
                    }
        
        return trends
    
    def _identify_top_performers(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Identify top performing ad units"""
        if 'Ad unit' not in df.columns:
            return []
        
        # Group by ad unit and calculate key metrics
        ad_unit_summary = df.groupby('Ad unit').agg({
            'Total revenue': 'sum',
            'Total code served count': 'sum',
            'Total CTR': 'mean',
            'Total fill rate': 'mean'
        }).reset_index()
        
        # Calculate CPM
        ad_unit_summary['CPM'] = (ad_unit_summary['Total revenue'] / ad_unit_summary['Total code served count'] * 1000)
        
        # Sort by revenue and get top performers
        top_performers = ad_unit_summary.nlargest(self.dashboard_config.get('top_performers_limit', 10), 'Total revenue')
        
        performers = []
        for _, row in top_performers.iterrows():
            performers.append({
                'ad_unit': str(row['Ad unit']),
                'total_revenue': float(row['Total revenue']),
                'total_impressions': float(row['Total code served count']),
                'average_ctr': float(row['Total CTR']),
                'average_fill_rate': float(row['Total fill rate']),
                'cpm': float(row['CPM']) if not np.isnan(row['CPM']) else 0,
                'performance_score': self._calculate_performance_score(row)
            })
        
        return performers
    
    def _identify_underperformers(self, df: pd.DataFrame) -> List[Dict[str, Any]]:
        """Identify underperforming ad units"""
        if 'Ad unit' not in df.columns:
            return []
        
        ad_unit_summary = df.groupby('Ad unit').agg({
            'Total revenue': 'sum',
            'Total code served count': 'sum',
            'Total CTR': 'mean',
            'Total fill rate': 'mean'
        }).reset_index()
        
        # Calculate performance scores
        ad_unit_summary['performance_score'] = ad_unit_summary.apply(self._calculate_performance_score, axis=1)
        
        # Get bottom performers (excluding ad units with very low impressions)
        min_impressions = ad_unit_summary['Total code served count'].quantile(0.1)
        filtered_units = ad_unit_summary[ad_unit_summary['Total code served count'] >= min_impressions]
        
        underperformers = filtered_units.nsmallest(10, 'performance_score')
        
        performers = []
        for _, row in underperformers.iterrows():
            performers.append({
                'ad_unit': str(row['Ad unit']),
                'total_revenue': float(row['Total revenue']),
                'total_impressions': float(row['Total code served count']),
                'average_ctr': float(row['Total CTR']),
                'average_fill_rate': float(row['Total fill rate']),
                'performance_score': float(row['performance_score']),
                'issues': self._identify_unit_issues(row)
            })
        
        return performers
    
    def _calculate_health_score(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Calculate overall system health score"""
        weights = self.dashboard_config.get('health_score_weights', {
            'revenue_weight': 0.4,
            'fill_rate_weight': 0.3,
            'ctr_weight': 0.2,
            'impression_weight': 0.1
        })
        
        health_components = {}
        overall_score = 0
        
        # Revenue health (based on recent trends)
        if 'Total revenue' in df.columns:
            recent_data = df.tail(10)  # Last 10 records
            revenue_trend = recent_data['Total revenue'].mean()
            revenue_score = min(100, max(0, revenue_trend / df['Total revenue'].mean() * 100))
            health_components['revenue_score'] = float(revenue_score)
            overall_score += revenue_score * weights['revenue_weight']
        
        # Fill rate health
        if 'Total fill rate' in df.columns:
            avg_fill_rate = df['Total fill rate'].mean()
            fill_rate_score = min(100, avg_fill_rate)
            health_components['fill_rate_score'] = float(fill_rate_score)
            overall_score += fill_rate_score * weights['fill_rate_weight']
        
        # CTR health
        if 'Total CTR' in df.columns:
            avg_ctr = df['Total CTR'].mean()
            ctr_score = min(100, avg_ctr * 10)  # Scale CTR to 0-100
            health_components['ctr_score'] = float(ctr_score)
            overall_score += ctr_score * weights['ctr_weight']
        
        # Impression volume health
        if 'Total code served count' in df.columns:
            recent_impressions = df.tail(10)['Total code served count'].mean()
            overall_impressions = df['Total code served count'].mean()
            impression_score = min(100, recent_impressions / overall_impressions * 100) if overall_impressions > 0 else 0
            health_components['impression_score'] = float(impression_score)
            overall_score += impression_score * weights['impression_weight']
        
        return {
            'overall_score': float(overall_score),
            'components': health_components,
            'status': 'excellent' if overall_score >= 80 else 'good' if overall_score >= 60 else 'needs_attention'
        }
    
    def _analyze_correlations(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze correlations between metrics"""
        correlations = {}
        
        numeric_columns = ['Total revenue', 'Total fill rate', 'Total CTR', 'Total code served count']
        available_columns = [col for col in numeric_columns if col in df.columns]
        
        if len(available_columns) >= 2:
            corr_matrix = df[available_columns].corr()
            
            # Convert to serializable format
            for col1 in available_columns:
                correlations[col1] = {}
                for col2 in available_columns:
                    if col1 != col2:
                        corr_value = corr_matrix.loc[col1, col2]
                        correlations[col1][col2] = float(corr_value) if not np.isnan(corr_value) else 0
        
        return correlations
    
    def _generate_forecasts(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Generate simple forecasts based on trends"""
        forecasts = {}
        
        if 'Date' not in df.columns or len(df) < 7:
            return forecasts
        
        forecast_days = self.config.get('analysis', {}).get('forecasting_days', 7)
        
        # Group by date for daily aggregation
        daily_data = df.groupby('Date').agg({
            'Total revenue': 'sum',
            'Total code served count': 'sum'
        }).reset_index()
        
        if len(daily_data) >= 3:
            for metric in ['Total revenue', 'Total code served count']:
                if metric in daily_data.columns:
                    values = daily_data[metric].values
                    
                    # Simple linear extrapolation
                    x = np.arange(len(values))
                    slope, intercept, _, _, _ = stats.linregress(x, values)
                    
                    # Forecast next N days
                    forecast_x = np.arange(len(values), len(values) + forecast_days)
                    forecast_values = slope * forecast_x + intercept
                    
                    forecasts[metric] = {
                        'forecasted_values': forecast_values.tolist(),
                        'trend_slope': float(slope),
                        'confidence': 'low'  # Simple forecasting has low confidence
                    }
        
        return forecasts
    
    def get_dashboard_summary(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Get dashboard summary data"""
        return {
            'summary_metrics': self._calculate_summary_metrics(df),
            'health_score': self._calculate_health_score(df),
            'top_performers': self._identify_top_performers(df)[:5],
            'recent_alerts': self._detect_performance_drops(df)[:5],
            'trends': self._analyze_trends(df)
        }
    
    # Helper methods
    def _get_drop_severity(self, change: float, alert_type: str) -> Optional[str]:
        """Determine severity of performance drop"""
        if change >= 0:  # Not a drop
            return None
        
        abs_change = abs(change)
        
        if alert_type in self.alert_thresholds:
            if abs_change >= abs(self.alert_thresholds.get(f"{alert_type}_critical", -30)):
                return 'critical'
            elif abs_change >= abs(self.alert_thresholds.get(f"{alert_type}_high", -20)):
                return 'high'
            elif abs_change >= abs(self.alert_thresholds.get(f"{alert_type}_medium", -10)):
                return 'medium'
            elif abs_change >= abs(self.alert_thresholds.get(f"{alert_type}_low", -5)):
                return 'low'
        
        return None
    
    def _severity_order(self, severity: str) -> int:
        """Get numeric order for severity sorting"""
        order_map = {'critical': 4, 'high': 3, 'medium': 2, 'low': 1}
        return order_map.get(severity, 0)
    
    def _calculate_performance_score(self, row: pd.Series) -> float:
        """Calculate performance score for an ad unit"""
        score = 0
        weights = self.dashboard_config.get('health_score_weights', {})
        
        # Revenue weight
        if 'Total revenue' in row and pd.notna(row['Total revenue']):
            revenue_score = min(100, row['Total revenue'] / 100)  # Normalize to 0-100
            score += revenue_score * weights.get('revenue_weight', 0.4)
        
        # Fill rate weight
        if 'Total fill rate' in row and pd.notna(row['Total fill rate']):
            score += row['Total fill rate'] * weights.get('fill_rate_weight', 0.3)
        
        # CTR weight
        if 'Total CTR' in row and pd.notna(row['Total CTR']):
            ctr_score = min(100, row['Total CTR'] * 10)
            score += ctr_score * weights.get('ctr_weight', 0.2)
        
        # Impression weight
        if 'Total code served count' in row and pd.notna(row['Total code served count']):
            impression_score = min(100, row['Total code served count'] / 10000 * 100)
            score += impression_score * weights.get('impression_weight', 0.1)
        
        return score
    
    def _identify_unit_issues(self, row: pd.Series) -> List[str]:
        """Identify specific issues with an ad unit"""
        issues = []
        
        if 'Total fill rate' in row and pd.notna(row['Total fill rate']):
            if row['Total fill rate'] < 70:
                issues.append('Low fill rate')
        
        if 'Total CTR' in row and pd.notna(row['Total CTR']):
            if row['Total CTR'] < 1.0:
                issues.append('Low click-through rate')
        
        if 'Total revenue' in row and pd.notna(row['Total revenue']):
            if row['Total revenue'] < 10:
                issues.append('Low revenue generation')
        
        return issues