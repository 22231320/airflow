from dataclasses import dataclass
from typing import Optional, List, Dict, Any
from datetime import datetime
import pandas as pd

@dataclass
class PerformanceMetrics:
    """Container for performance metrics."""
    impressions: int
    unfilled_impressions: int
    revenue: float
    ctr: float
    ad_requests: int
    fill_rate: float
    cpm: Optional[float] = None
    cpc: Optional[float] = None
    viewability: Optional[float] = None
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'PerformanceMetrics':
        """Create PerformanceMetrics from dictionary."""
        return cls(
            impressions=data.get('impressions', 0),
            unfilled_impressions=data.get('unfilled_impressions', 0),
            revenue=data.get('revenue', 0.0),
            ctr=data.get('ctr', 0.0),
            ad_requests=data.get('ad_requests', 0),
            fill_rate=data.get('fill_rate', 0.0),
            cpm=data.get('cpm'),
            cpc=data.get('cpc'),
            viewability=data.get('viewability')
        )

@dataclass
class AdPerformanceData:
    """Container for ad unit performance data."""
    ad_unit: str
    ad_unit_id: Optional[str]
    date: datetime
    metrics: PerformanceMetrics
    device: Optional[str] = None
    geo: Optional[str] = None
    platform: Optional[str] = None
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AdPerformanceData':
        """Create AdPerformanceData from dictionary."""
        return cls(
            ad_unit=data['ad_unit'],
            ad_unit_id=data.get('ad_unit_id'),
            date=pd.to_datetime(data['date']),
            metrics=PerformanceMetrics.from_dict(data),
            device=data.get('device'),
            geo=data.get('geo'),
            platform=data.get('platform')
        )
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            'ad_unit': self.ad_unit,
            'ad_unit_id': self.ad_unit_id,
            'date': self.date.isoformat(),
            'impressions': self.metrics.impressions,
            'unfilled_impressions': self.metrics.unfilled_impressions,
            'revenue': self.metrics.revenue,
            'ctr': self.metrics.ctr,
            'ad_requests': self.metrics.ad_requests,
            'fill_rate': self.metrics.fill_rate,
            'cpm': self.metrics.cpm,
            'cpc': self.metrics.cpc,
            'viewability': self.metrics.viewability,
            'device': self.device,
            'geo': self.geo,
            'platform': self.platform
        }