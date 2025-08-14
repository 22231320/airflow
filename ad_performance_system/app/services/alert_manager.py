import json
import uuid
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from pathlib import Path
from loguru import logger

class AlertManager:
    """Service for managing alerts and notifications"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize alert manager
        
        Args:
            config: System configuration
        """
        self.config = config
        self.alert_thresholds = config.get('alert_thresholds', {})
        self.notifications = config.get('notifications', {})
        
        # Alert storage
        self.alerts_dir = Path("data/alerts")
        self.alerts_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_alerts(self, analysis_results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Generate alerts based on analysis results
        
        Args:
            analysis_results: Results from performance analysis
            
        Returns:
            List of generated alerts
        """
        logger.info("Generating alerts from analysis results")
        
        alerts = []
        timestamp = datetime.now()
        
        # Process performance drops
        for drop in analysis_results.get('performance_drops', []):
            alert = self._create_alert(
                alert_type='performance_drop',
                severity=drop['severity'],
                title=f"Performance Drop Detected: {drop['ad_unit']}",
                message=self._format_drop_message(drop),
                data=drop,
                timestamp=timestamp
            )
            alerts.append(alert)
        
        # Process performance increases (positive alerts)
        for increase in analysis_results.get('performance_increases', []):
            alert = self._create_alert(
                alert_type='performance_increase',
                severity='positive',
                title=f"Performance Increase: {increase['ad_unit']}",
                message=self._format_increase_message(increase),
                data=increase,
                timestamp=timestamp
            )
            alerts.append(alert)
        
        # Process anomalies
        high_priority_anomalies = [a for a in analysis_results.get('anomalies', []) if a['severity'] == 'high'][:10]
        for anomaly in high_priority_anomalies:
            alert = self._create_alert(
                alert_type='anomaly',
                severity=anomaly['severity'],
                title=f"Anomaly Detected: {anomaly['ad_unit']}",
                message=self._format_anomaly_message(anomaly),
                data=anomaly,
                timestamp=timestamp
            )
            alerts.append(alert)
        
        # Health score alerts
        health_score = analysis_results.get('health_score', {})
        if health_score.get('overall_score', 100) < 60:
            alert = self._create_alert(
                alert_type='health_score',
                severity='high' if health_score.get('overall_score', 100) < 40 else 'medium',
                title="System Health Score Alert",
                message=f"Overall health score has dropped to {health_score.get('overall_score', 0):.1f}%",
                data=health_score,
                timestamp=timestamp
            )
            alerts.append(alert)
        
        # Trend alerts
        trends = analysis_results.get('trends', {})
        for trend_name, trend_data in trends.items():
            if isinstance(trend_data, dict) and trend_data.get('trend_direction') == 'decreasing':
                if trend_data.get('significance') == 'significant' and abs(trend_data.get('total_change_percentage', 0)) > 15:
                    alert = self._create_alert(
                        alert_type='negative_trend',
                        severity='medium',
                        title=f"Negative Trend Alert: {trend_name.replace('_', ' ').title()}",
                        message=f"Significant decreasing trend detected: {trend_data.get('total_change_percentage', 0):.1f}% change",
                        data=trend_data,
                        timestamp=timestamp
                    )
                    alerts.append(alert)
        
        # Save alerts
        for alert in alerts:
            self._save_alert(alert)
        
        # Sort alerts by priority
        alerts.sort(key=lambda x: (self._get_priority_order(x['severity']), x['timestamp']), reverse=True)
        
        logger.info(f"Generated {len(alerts)} alerts")
        return alerts
    
    def _create_alert(self, alert_type: str, severity: str, title: str, message: str, 
                     data: Dict[str, Any], timestamp: datetime) -> Dict[str, Any]:
        """Create a standardized alert object"""
        return {
            'id': str(uuid.uuid4()),
            'type': alert_type,
            'severity': severity,
            'title': title,
            'message': message,
            'timestamp': timestamp.isoformat(),
            'status': 'active',
            'data': data,
            'acknowledged': False,
            'acknowledged_by': None,
            'acknowledged_at': None,
            'resolved': False,
            'resolved_at': None
        }
    
    def _format_drop_message(self, drop: Dict[str, Any]) -> str:
        """Format message for performance drop alerts"""
        change = drop.get('change_percentage', 0)
        metric = drop.get('metric', 'Unknown metric')
        ad_unit = drop.get('ad_unit', 'Unknown ad unit')
        
        return (f"{metric} for {ad_unit} dropped by {abs(change):.1f}% "
                f"(from {drop.get('previous_value', 0):.2f} to {drop.get('current_value', 0):.2f})")
    
    def _format_increase_message(self, increase: Dict[str, Any]) -> str:
        """Format message for performance increase alerts"""
        change = increase.get('change_percentage', 0)
        metric = increase.get('metric', 'Unknown metric')
        ad_unit = increase.get('ad_unit', 'Unknown ad unit')
        
        return (f"{metric} for {ad_unit} increased by {change:.1f}% "
                f"(from {increase.get('previous_value', 0):.2f} to {increase.get('current_value', 0):.2f})")
    
    def _format_anomaly_message(self, anomaly: Dict[str, Any]) -> str:
        """Format message for anomaly alerts"""
        metric = anomaly.get('metric', 'Unknown metric')
        ad_unit = anomaly.get('ad_unit', 'Unknown ad unit')
        value = anomaly.get('value', 0)
        z_score = anomaly.get('z_score', 0)
        
        return (f"Unusual {metric} value detected for {ad_unit}: {value:.2f} "
                f"(Z-score: {z_score:.2f}, significantly different from normal pattern)")
    
    def _get_priority_order(self, severity: str) -> int:
        """Get numeric priority for severity sorting"""
        priority_map = {
            'critical': 5,
            'high': 4,
            'medium': 3,
            'low': 2,
            'positive': 1
        }
        return priority_map.get(severity, 0)
    
    def _save_alert(self, alert: Dict[str, Any]) -> None:
        """Save alert to storage"""
        try:
            alert_file = self.alerts_dir / f"{alert['id']}.json"
            with open(alert_file, 'w') as f:
                json.dump(alert, f, indent=2)
        except Exception as e:
            logger.error(f"Error saving alert {alert['id']}: {str(e)}")
    
    def get_alerts(self, file_id: str = None, status: str = None, 
                  severity: str = None, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Retrieve alerts with optional filtering
        
        Args:
            file_id: Filter by file ID (optional)
            status: Filter by status ('active', 'acknowledged', 'resolved')
            severity: Filter by severity level
            limit: Maximum number of alerts to return
            
        Returns:
            List of alerts matching criteria
        """
        alerts = []
        
        try:
            for alert_file in self.alerts_dir.glob("*.json"):
                with open(alert_file, 'r') as f:
                    alert = json.load(f)
                    
                    # Apply filters
                    if status and alert.get('status') != status:
                        continue
                    if severity and alert.get('severity') != severity:
                        continue
                    
                    alerts.append(alert)
                    
        except Exception as e:
            logger.error(f"Error loading alerts: {str(e)}")
        
        # Sort by timestamp (newest first)
        alerts.sort(key=lambda x: x.get('timestamp', ''), reverse=True)
        
        return alerts[:limit]
    
    def acknowledge_alert(self, alert_id: str, acknowledged_by: str) -> bool:
        """
        Acknowledge an alert
        
        Args:
            alert_id: Alert identifier
            acknowledged_by: User who acknowledged the alert
            
        Returns:
            True if successful
        """
        try:
            alert_file = self.alerts_dir / f"{alert_id}.json"
            if not alert_file.exists():
                return False
            
            with open(alert_file, 'r') as f:
                alert = json.load(f)
            
            alert['acknowledged'] = True
            alert['acknowledged_by'] = acknowledged_by
            alert['acknowledged_at'] = datetime.now().isoformat()
            alert['status'] = 'acknowledged'
            
            with open(alert_file, 'w') as f:
                json.dump(alert, f, indent=2)
            
            logger.info(f"Alert {alert_id} acknowledged by {acknowledged_by}")
            return True
            
        except Exception as e:
            logger.error(f"Error acknowledging alert {alert_id}: {str(e)}")
            return False
    
    def resolve_alert(self, alert_id: str) -> bool:
        """
        Mark an alert as resolved
        
        Args:
            alert_id: Alert identifier
            
        Returns:
            True if successful
        """
        try:
            alert_file = self.alerts_dir / f"{alert_id}.json"
            if not alert_file.exists():
                return False
            
            with open(alert_file, 'r') as f:
                alert = json.load(f)
            
            alert['resolved'] = True
            alert['resolved_at'] = datetime.now().isoformat()
            alert['status'] = 'resolved'
            
            with open(alert_file, 'w') as f:
                json.dump(alert, f, indent=2)
            
            logger.info(f"Alert {alert_id} resolved")
            return True
            
        except Exception as e:
            logger.error(f"Error resolving alert {alert_id}: {str(e)}")
            return False
    
    def get_alert_summary(self) -> Dict[str, Any]:
        """
        Get summary of all alerts
        
        Returns:
            Alert summary statistics
        """
        alerts = self.get_alerts(limit=1000)
        
        summary = {
            'total_alerts': len(alerts),
            'active_alerts': len([a for a in alerts if a.get('status') == 'active']),
            'acknowledged_alerts': len([a for a in alerts if a.get('status') == 'acknowledged']),
            'resolved_alerts': len([a for a in alerts if a.get('status') == 'resolved']),
            'by_severity': {},
            'by_type': {},
            'recent_alerts': alerts[:10]  # Last 10 alerts
        }
        
        # Count by severity
        for severity in ['critical', 'high', 'medium', 'low', 'positive']:
            summary['by_severity'][severity] = len([a for a in alerts if a.get('severity') == severity])
        
        # Count by type
        alert_types = set(a.get('type') for a in alerts)
        for alert_type in alert_types:
            summary['by_type'][alert_type] = len([a for a in alerts if a.get('type') == alert_type])
        
        return summary
    
    def cleanup_old_alerts(self, days_old: int = 30) -> int:
        """
        Clean up old resolved alerts
        
        Args:
            days_old: Remove alerts older than this many days
            
        Returns:
            Number of alerts cleaned up
        """
        cutoff_date = datetime.now() - timedelta(days=days_old)
        cleaned_count = 0
        
        try:
            for alert_file in self.alerts_dir.glob("*.json"):
                with open(alert_file, 'r') as f:
                    alert = json.load(f)
                
                # Only cleanup resolved alerts that are old enough
                if alert.get('status') == 'resolved':
                    alert_timestamp = datetime.fromisoformat(alert.get('timestamp', ''))
                    if alert_timestamp < cutoff_date:
                        alert_file.unlink()
                        cleaned_count += 1
                        
        except Exception as e:
            logger.error(f"Error cleaning up alerts: {str(e)}")
        
        logger.info(f"Cleaned up {cleaned_count} old alerts")
        return cleaned_count
    
    def send_notifications(self, alerts: List[Dict[str, Any]]) -> bool:
        """
        Send notifications for critical alerts
        
        Args:
            alerts: List of alerts to potentially notify about
            
        Returns:
            True if notifications sent successfully
        """
        if not self.notifications.get('email_alerts', False):
            return True
        
        critical_alerts = [a for a in alerts if a.get('severity') == 'critical']
        if not critical_alerts:
            return True
        
        # In a real implementation, this would integrate with email/Slack/etc.
        logger.info(f"Would send notifications for {len(critical_alerts)} critical alerts")
        
        # Placeholder for actual notification implementation
        # Could integrate with services like:
        # - SendGrid for email
        # - Slack API for Slack notifications
        # - Microsoft Teams webhooks
        # - Custom webhook endpoints
        
        return True
    
    def get_alert_trends(self, days: int = 30) -> Dict[str, Any]:
        """
        Get alert trends over time
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Alert trend data
        """
        cutoff_date = datetime.now() - timedelta(days=days)
        alerts = self.get_alerts(limit=10000)
        
        # Filter to recent alerts
        recent_alerts = [
            a for a in alerts 
            if datetime.fromisoformat(a.get('timestamp', '')) > cutoff_date
        ]
        
        # Group by day
        daily_counts = {}
        for alert in recent_alerts:
            date_str = alert.get('timestamp', '')[:10]  # Get YYYY-MM-DD part
            if date_str not in daily_counts:
                daily_counts[date_str] = {'total': 0, 'critical': 0, 'high': 0}
            
            daily_counts[date_str]['total'] += 1
            if alert.get('severity') in ['critical', 'high']:
                daily_counts[date_str][alert.get('severity')] += 1
        
        return {
            'daily_counts': daily_counts,
            'total_recent_alerts': len(recent_alerts),
            'average_daily_alerts': len(recent_alerts) / days if days > 0 else 0
        }