import uuid
from typing import List, Dict, Any
from datetime import datetime
from app.models.analysis_result import Recommendation

class RecommendationEngine:
    """Engine for generating actionable recommendations based on performance analysis."""
    
    def __init__(self):
        self.recommendation_id_counter = 0
    
    def generate_recommendations(self, analysis_results: Dict[str, Any], alerts: List) -> List[Recommendation]:
        """
        Generate actionable recommendations based on analysis results and alerts.
        
        Args:
            analysis_results: Results from PerformanceAnalyzer
            alerts: List of generated alerts
            
        Returns:
            List of Recommendation objects
        """
        recommendations = []
        
        # Generate recommendations based on performance drops
        if 'performance_drops' in analysis_results:
            for drop in analysis_results['performance_drops']:
                rec = self._create_drop_recommendation(drop)
                if rec:
                    recommendations.append(rec)
        
        # Generate recommendations based on top performers
        if 'top_performers' in analysis_results:
            rec = self._create_top_performer_recommendation(analysis_results['top_performers'])
            if rec:
                recommendations.append(rec)
        
        # Generate recommendations based on correlations
        if 'correlations' in analysis_results:
            for correlation_name, correlation_value in analysis_results['correlations'].items():
                if abs(correlation_value) > 0.7:  # Strong correlation
                    rec = self._create_correlation_recommendation(correlation_name, correlation_value)
                    if rec:
                        recommendations.append(rec)
        
        # Generate recommendations based on trends
        if 'trends' in analysis_results:
            for metric, trend in analysis_results['trends'].items():
                if trend['direction'] == 'decreasing':
                    rec = self._create_trend_recommendation(metric, trend)
                    if rec:
                        recommendations.append(rec)
        
        # Generate recommendations based on anomalies
        if 'anomalies' in analysis_results:
            for anomaly in analysis_results['anomalies']:
                rec = self._create_anomaly_recommendation(anomaly)
                if rec:
                    recommendations.append(rec)
        
        return recommendations
    
    def _create_drop_recommendation(self, drop_data: Dict[str, Any]) -> Recommendation:
        """Create recommendation for performance drops."""
        try:
            metric = drop_data['metric']
            ad_unit = drop_data['ad_unit']
            change_percentage = abs(drop_data['change_percentage'])
            
            if metric == 'revenue':
                if change_percentage > 20:
                    priority = "High"
                    impact = "Significant revenue loss"
                    action_items = [
                        f"Immediately investigate {ad_unit} performance",
                        "Review floor price optimization",
                        "Check for technical issues or ad blocking",
                        "Analyze competitive landscape changes"
                    ]
                else:
                    priority = "Medium"
                    impact = "Moderate revenue impact"
                    action_items = [
                        f"Monitor {ad_unit} performance closely",
                        "Review pricing strategy",
                        "Check inventory quality"
                    ]
                
                return Recommendation(
                    id=str(uuid.uuid4()),
                    ad_unit=ad_unit,
                    category="Revenue Optimization",
                    title=f"Address Revenue Drop in {ad_unit}",
                    description=f"Revenue dropped {change_percentage:.1f}% for {ad_unit}. Immediate investigation required to prevent further losses.",
                    impact=impact,
                    priority=priority,
                    action_items=action_items,
                    estimated_improvement=f"Potential {change_percentage * 0.5:.1f}% revenue recovery"
                )
            
            elif metric == 'fill_rate':
                priority = "Medium" if change_percentage > 10 else "Low"
                impact = "Reduced inventory monetization"
                action_items = [
                    f"Review demand sources for {ad_unit}",
                    "Check ad server configuration",
                    "Investigate header bidding setup",
                    "Review ad unit placement"
                ]
                
                return Recommendation(
                    id=str(uuid.uuid4()),
                    ad_unit=ad_unit,
                    category="Inventory Optimization",
                    title=f"Improve Fill Rate for {ad_unit}",
                    description=f"Fill rate decreased {change_percentage:.1f}% for {ad_unit}. This impacts overall revenue potential.",
                    impact=impact,
                    priority=priority,
                    action_items=action_items,
                    estimated_improvement="5-15% fill rate improvement"
                )
            
            elif metric == 'ctr':
                priority = "Medium"
                impact = "Reduced user engagement"
                action_items = [
                    f"Review ad creative quality for {ad_unit}",
                    "Check ad placement and user experience",
                    "Analyze audience targeting",
                    "Review ad format optimization"
                ]
                
                return Recommendation(
                    id=str(uuid.uuid4()),
                    ad_unit=ad_unit,
                    category="Creative Optimization",
                    title=f"Optimize CTR for {ad_unit}",
                    description=f"CTR dropped {change_percentage:.1f}% for {ad_unit}. This affects overall campaign effectiveness.",
                    impact=impact,
                    priority=priority,
                    action_items=action_items,
                    estimated_improvement="10-25% CTR improvement"
                )
            
        except Exception as e:
            print(f"Error creating drop recommendation: {e}")
            return None
    
    def _create_top_performer_recommendation(self, top_performers: List[Dict[str, Any]]) -> Recommendation:
        """Create recommendation based on top performers."""
        try:
            if not top_performers:
                return None
            
            top_performer = top_performers[0]
            ad_unit = top_performer['ad_unit']
            
            return Recommendation(
                id=str(uuid.uuid4()),
                ad_unit=ad_unit,
                category="Strategy Replication",
                title=f"Replicate Success Strategy from {ad_unit}",
                description=f"{ad_unit} is the top performer with ${top_performer['revenue']:.2f} average revenue. Analyze and replicate its successful strategy.",
                impact="High revenue potential",
                priority="Medium",
                action_items=[
                    f"Analyze {ad_unit} configuration and settings",
                    "Identify key success factors",
                    "Apply similar strategy to underperforming units",
                    "Monitor performance improvements"
                ],
                estimated_improvement="15-30% revenue improvement for similar units"
            )
            
        except Exception as e:
            print(f"Error creating top performer recommendation: {e}")
            return None
    
    def _create_correlation_recommendation(self, correlation_name: str, correlation_value: float) -> Recommendation:
        """Create recommendation based on strong correlations."""
        try:
            if 'revenue_vs_fill_rate' in correlation_name:
                return Recommendation(
                    id=str(uuid.uuid4()),
                    ad_unit="Overall",
                    category="Performance Correlation",
                    title="Strong Fill Rate vs Revenue Correlation",
                    description=f"Fill rate and revenue show strong correlation ({correlation_value:.3f}). Optimizing fill rate will directly impact revenue.",
                    impact="High revenue impact",
                    priority="Medium",
                    action_items=[
                        "Focus on fill rate optimization strategies",
                        "Review demand source partnerships",
                        "Optimize ad server configuration",
                        "Implement header bidding if not present"
                    ],
                    estimated_improvement="10-20% revenue improvement through fill rate optimization"
                )
            
            elif 'revenue_vs_ctr' in correlation_name:
                return Recommendation(
                    id=str(uuid.uuid4()),
                    ad_unit="Overall",
                    category="Performance Correlation",
                    title="Strong CTR vs Revenue Correlation",
                    description=f"CTR and revenue show strong correlation ({correlation_value:.3f}). Improving click-through rates will boost revenue.",
                    impact="High revenue impact",
                    priority="Medium",
                    action_items=[
                        "Focus on creative quality and relevance",
                        "Optimize ad placements",
                        "Improve user experience",
                        "Review audience targeting"
                    ],
                    estimated_improvement="15-25% revenue improvement through CTR optimization"
                )
            
        except Exception as e:
            print(f"Error creating correlation recommendation: {e}")
            return None
    
    def _create_trend_recommendation(self, metric: str, trend_data: Dict[str, Any]) -> Recommendation:
        """Create recommendation for declining trends."""
        try:
            strength = trend_data['strength']
            
            if strength > 20:
                priority = "High"
                impact = "Significant performance decline"
            elif strength > 10:
                priority = "Medium"
                impact = "Moderate performance decline"
            else:
                priority = "Low"
                impact = "Minor performance decline"
            
            return Recommendation(
                id=str(uuid.uuid4()),
                ad_unit="Overall",
                category="Trend Analysis",
                title=f"Address Declining {metric.title()} Trend",
                description=f"Overall {metric} is declining by {strength:.1f}%. This trend requires attention to prevent further deterioration.",
                impact=impact,
                priority=priority,
                action_items=[
                    f"Investigate root cause of {metric} decline",
                    "Review overall strategy and market conditions",
                    "Check for seasonal or external factors",
                    f"Implement {metric} optimization strategies"
                ],
                estimated_improvement=f"Potential {strength * 0.3:.1f}% {metric} improvement"
            )
            
        except Exception as e:
            print(f"Error creating trend recommendation: {e}")
            return None
    
    def _create_anomaly_recommendation(self, anomaly_data: Dict[str, Any]) -> Recommendation:
        """Create recommendation for anomalies."""
        try:
            metric = anomaly_data['metric']
            ad_unit = anomaly_data['ad_unit']
            z_score = anomaly_data['z_score']
            
            if z_score > 4:
                priority = "High"
                impact = "Critical performance anomaly"
            elif z_score > 3:
                priority = "Medium"
                impact = "Significant performance anomaly"
            else:
                priority = "Low"
                impact = "Minor performance anomaly"
            
            return Recommendation(
                id=str(uuid.uuid4()),
                ad_unit=ad_unit,
                category="Anomaly Investigation",
                title=f"Investigate {metric.title()} Anomaly in {ad_unit}",
                description=f"Unusual {metric} pattern detected in {ad_unit} (Z-score: {z_score:.2f}). Investigation required to understand the cause.",
                impact=impact,
                priority=priority,
                action_items=[
                    f"Investigate {metric} anomaly for {ad_unit}",
                    "Check for data quality issues or reporting errors",
                    "Review recent changes or campaigns",
                    "Monitor for similar patterns in other ad units"
                ],
                estimated_improvement="Prevent future performance issues"
            )
            
        except Exception as e:
            print(f"Error creating anomaly recommendation: {e}")
            return None
    
    def get_recommendation_summary(self, recommendations: List[Recommendation]) -> Dict[str, Any]:
        """Generate summary statistics for recommendations."""
        if not recommendations:
            return {
                'total_recommendations': 0,
                'high_priority_count': 0,
                'medium_priority_count': 0,
                'low_priority_count': 0,
                'categories': {}
            }
        
        summary = {
            'total_recommendations': len(recommendations),
            'high_priority_count': len([r for r in recommendations if r.priority == "High"]),
            'medium_priority_count': len([r for r in recommendations if r.priority == "Medium"]),
            'low_priority_count': len([r for r in recommendations if r.priority == "Low"]),
            'categories': {}
        }
        
        # Count by category
        for rec in recommendations:
            category = rec.category
            if category not in summary['categories']:
                summary['categories'][category] = 0
            summary['categories'][category] += 1
        
        return summary