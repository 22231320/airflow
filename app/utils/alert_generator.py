import uuid
from typing import List, Dict, Any
from datetime import datetime
from app.models.analysis_result import Alert, AlertType, AlertSeverity

class AlertGenerator:
    """Generator for creating structured alerts from performance analysis."""
    
    def __init__(self):
        self.alert_id_counter = 0
    
    def generate_alerts(self, analysis_results: Dict[str, Any]) -> List[Alert]:
        """
        Generate alerts from performance analysis results.
        
        Args:
            analysis_results: Results from PerformanceAnalyzer
            
        Returns:
            List of Alert objects
        """
        alerts = []
        
        # Generate alerts for performance drops
        if 'performance_drops' in analysis_results:
            for drop in analysis_results['performance_drops']:
                alert = self._create_performance_drop_alert(drop)
                if alert:
                    alerts.append(alert)
        
        # Generate alerts for anomalies
        if 'anomalies' in analysis_results:
            for anomaly in analysis_results['anomalies']:
                alert = self._create_anomaly_alert(anomaly)
                if alert:
                    alerts.append(alert)
        
        # Generate alerts for trends
        if 'trends' in analysis_results:
            for metric, trend in analysis_results['trends'].items():
                if trend['direction'] == 'decreasing' and trend['strength'] > 10:
                    alert = self._create_trend_alert(metric, trend)
                    if alert:
                        alerts.append(alert)
        
        return alerts
    
    def _create_performance_drop_alert(self, drop_data: Dict[str, Any]) -> Alert:
        """Create alert for performance drops."""
        try:
            # Map metric to alert type
            metric_to_type = {
                'revenue': AlertType.REVENUE_DROP,
                'fill_rate': AlertType.FILL_RATE_DROP,
                'ctr': AlertType.CTR_DROP,
                'impressions': AlertType.IMPRESSION_DROP
            }
            
            alert_type = metric_to_type.get(drop_data['metric'], AlertType.ANOMALY)
            
            # Map severity
            severity_mapping = {
                'critical': AlertSeverity.CRITICAL,
                'high': AlertSeverity.HIGH,
                'medium': AlertSeverity.MEDIUM,
                'low': AlertSeverity.LOW
            }
            
            severity = severity_mapping.get(drop_data['severity'], AlertSeverity.MEDIUM)
            
            # Generate recommendations based on the type of drop
            recommendations = self._generate_drop_recommendations(drop_data)
            
            alert = Alert(
                id=str(uuid.uuid4()),
                type=alert_type,
                severity=severity,
                ad_unit=drop_data['ad_unit'],
                metric=drop_data['metric'],
                current_value=drop_data['current_value'],
                previous_value=drop_data['previous_value'],
                change_percentage=drop_data['change_percentage'],
                message=drop_data['message'],
                timestamp=drop_data['date'],
                recommendations=recommendations
            )
            
            return alert
            
        except Exception as e:
            print(f"Error creating performance drop alert: {e}")
            return None
    
    def _create_anomaly_alert(self, anomaly_data: Dict[str, Any]) -> Alert:
        """Create alert for statistical anomalies."""
        try:
            # Determine severity based on Z-score
            z_score = anomaly_data['z_score']
            if z_score > 4:
                severity = AlertSeverity.CRITICAL
            elif z_score > 3:
                severity = AlertSeverity.HIGH
            else:
                severity = AlertSeverity.MEDIUM
            
            # Generate recommendations for anomalies
            recommendations = self._generate_anomaly_recommendations(anomaly_data)
            
            alert = Alert(
                id=str(uuid.uuid4()),
                type=AlertType.ANOMALY,
                severity=severity,
                ad_unit=anomaly_data['ad_unit'],
                metric=anomaly_data['metric'],
                current_value=anomaly_data['value'],
                previous_value=anomaly_data['value'],  # For anomalies, we don't have previous
                change_percentage=0.0,  # Not applicable for anomalies
                message=anomaly_data['message'],
                timestamp=anomaly_data['date'],
                recommendations=recommendations
            )
            
            return alert
            
        except Exception as e:
            print(f"Error creating anomaly alert: {e}")
            return None
    
    def _create_trend_alert(self, metric: str, trend_data: Dict[str, Any]) -> Alert:
        """Create alert for declining trends."""
        try:
            # Determine severity based on trend strength
            strength = trend_data['strength']
            if strength > 30:
                severity = AlertSeverity.CRITICAL
            elif strength > 20:
                severity = AlertSeverity.HIGH
            elif strength > 10:
                severity = AlertSeverity.MEDIUM
            else:
                severity = AlertSeverity.LOW
            
            # Generate recommendations for trends
            recommendations = self._generate_trend_recommendations(metric, trend_data)
            
            alert = Alert(
                id=str(uuid.uuid4()),
                type=AlertType.ANOMALY,  # Use anomaly type for trends
                severity=severity,
                ad_unit="Overall",  # Trend applies to overall performance
                metric=metric,
                current_value=trend_data['end_value'],
                previous_value=trend_data['start_value'],
                change_percentage=trend_data['change_percentage'],
                message=f"Overall {metric} trend is declining by {strength:.1f}%",
                timestamp=datetime.now(),
                recommendations=recommendations
            )
            
            return alert
            
        except Exception as e:
            print(f"Error creating trend alert: {e}")
            return None
    
    def _generate_drop_recommendations(self, drop_data: Dict[str, Any]) -> List[str]:
        """Generate recommendations for performance drops."""
        recommendations = []
        metric = drop_data['metric']
        ad_unit = drop_data['ad_unit']
        
        if metric == 'revenue':
            recommendations.extend([
                f"Investigate inventory quality for {ad_unit}",
                "Review floor price settings",
                "Check for ad blocking or technical issues",
                "Analyze competitive landscape changes"
            ])
        elif metric == 'fill_rate':
            recommendations.extend([
                f"Review demand sources for {ad_unit}",
                "Check ad server configuration",
                "Investigate header bidding setup",
                "Review ad unit placement and visibility"
            ])
        elif metric == 'ctr':
            recommendations.extend([
                f"Review ad creative quality for {ad_unit}",
                "Check ad placement and user experience",
                "Analyze audience targeting",
                "Review ad format and size optimization"
            ])
        elif metric == 'impressions':
            recommendations.extend([
                f"Check traffic sources for {ad_unit}",
                "Review site performance and loading speed",
                "Investigate content changes",
                "Check for technical issues or outages"
            ])
        
        return recommendations
    
    def _generate_anomaly_recommendations(self, anomaly_data: Dict[str, Any]) -> List[str]:
        """Generate recommendations for anomalies."""
        recommendations = [
            f"Investigate unusual {anomaly_data['metric']} pattern for {anomaly_data['ad_unit']}",
            "Check for data quality issues or reporting errors",
            "Review recent changes or campaigns",
            "Monitor for similar patterns in other ad units"
        ]
        
        return recommendations
    
    def _generate_trend_recommendations(self, metric: str, trend_data: Dict[str, Any]) -> List[str]:
        """Generate recommendations for declining trends."""
        recommendations = [
            f"Investigate root cause of declining {metric} trend",
            "Review overall strategy and market conditions",
            "Check for seasonal or external factors",
            "Implement optimization strategies to reverse trend"
        ]
        
        return recommendations
    
    def get_alert_summary(self, alerts: List[Alert]) -> Dict[str, Any]:
        """Generate summary statistics for alerts."""
        if not alerts:
            return {
                'total_alerts': 0,
                'critical_count': 0,
                'high_count': 0,
                'medium_count': 0,
                'low_count': 0
            }
        
        summary = {
            'total_alerts': len(alerts),
            'critical_count': len([a for a in alerts if a.severity == AlertSeverity.CRITICAL]),
            'high_count': len([a for a in alerts if a.severity == AlertSeverity.HIGH]),
            'medium_count': len([a for a in alerts if a.severity == AlertSeverity.MEDIUM]),
            'low_count': len([a for a in alerts if a.severity == AlertSeverity.LOW])
        }
        
        return summary