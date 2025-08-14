from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from datetime import datetime
from enum import Enum

class AlertSeverity(Enum):
    """Alert severity levels."""
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"

class AlertType(Enum):
    """Types of alerts."""
    REVENUE_DROP = "revenue_drop"
    FILL_RATE_DROP = "fill_rate_drop"
    CTR_DROP = "ctr_drop"
    IMPRESSION_DROP = "impression_drop"
    UNFILLED_SPIKE = "unfilled_spike"
    PERFORMANCE_INCREASE = "performance_increase"
    ANOMALY = "anomaly"

@dataclass
class Alert:
    """Alert information for performance issues or improvements."""
    id: str
    type: AlertType
    severity: AlertSeverity
    ad_unit: str
    metric: str
    current_value: float
    previous_value: float
    change_percentage: float
    message: str
    timestamp: datetime
    acknowledged: bool = False
    recommendations: List[str] = None
    
    def __post_init__(self):
        if self.recommendations is None:
            self.recommendations = []
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'id': self.id,
            'type': self.type.value,
            'severity': self.severity.value,
            'ad_unit': self.ad_unit,
            'metric': self.metric,
            'current_value': self.current_value,
            'previous_value': self.previous_value,
            'change_percentage': self.change_percentage,
            'message': self.message,
            'timestamp': self.timestamp.isoformat(),
            'acknowledged': self.acknowledged,
            'recommendations': self.recommendations
        }

@dataclass
class Recommendation:
    """Actionable recommendation for performance optimization."""
    id: str
    ad_unit: str
    category: str
    title: str
    description: str
    impact: str
    priority: str
    action_items: List[str]
    estimated_improvement: Optional[str] = None
    timestamp: datetime = None
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'id': self.id,
            'ad_unit': self.ad_unit,
            'category': self.category,
            'title': self.title,
            'description': self.description,
            'impact': self.impact,
            'priority': self.priority,
            'action_items': self.action_items,
            'estimated_improvement': self.estimated_improvement,
            'timestamp': self.timestamp.isoformat()
        }

@dataclass
class AnalysisResult:
    """Complete analysis result for uploaded data."""
    analysis_id: str
    upload_timestamp: datetime
    data_summary: Dict[str, Any]
    alerts: List[Alert]
    recommendations: List[Recommendation]
    performance_score: float
    top_performers: List[Dict[str, Any]]
    bottom_performers: List[Dict[str, Any]]
    trends: Dict[str, Any]
    anomalies: List[Dict[str, Any]]
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'analysis_id': self.analysis_id,
            'upload_timestamp': self.upload_timestamp.isoformat(),
            'data_summary': self.data_summary,
            'alerts': [alert.to_dict() for alert in self.alerts],
            'recommendations': [rec.to_dict() for rec in self.recommendations],
            'performance_score': self.performance_score,
            'top_performers': self.top_performers,
            'bottom_performers': self.bottom_performers,
            'trends': self.trends,
            'anomalies': self.anomalies
        }