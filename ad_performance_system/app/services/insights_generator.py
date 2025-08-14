import pandas as pd
import numpy as np
import json
import os
from datetime import datetime
from typing import Dict, Any, List, Optional
from pathlib import Path
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import xlsxwriter
from loguru import logger

class InsightsGenerator:
    """Service for generating insights and recommendations"""
    
    def __init__(self, config: Dict[str, Any]):
        """
        Initialize insights generator
        
        Args:
            config: System configuration
        """
        self.config = config
        self.exports_dir = Path("data/exports")
        self.exports_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_insights(self, analysis_results: Dict[str, Any], alerts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Generate comprehensive insights and recommendations
        
        Args:
            analysis_results: Results from performance analysis
            alerts: Generated alerts
            
        Returns:
            Dictionary containing insights and recommendations
        """
        logger.info("Generating insights and recommendations")
        
        insights = {
            'executive_summary': self._generate_executive_summary(analysis_results, alerts),
            'key_insights': self._generate_key_insights(analysis_results),
            'recommendations': self._generate_recommendations(analysis_results, alerts),
            'optimization_opportunities': self._identify_optimization_opportunities(analysis_results),
            'risk_assessment': self._assess_risks(analysis_results, alerts),
            'performance_benchmarks': self._generate_benchmarks(analysis_results),
            'action_items': self._generate_action_items(analysis_results, alerts),
            'generated_at': datetime.now().isoformat()
        }
        
        logger.info("Insights generation completed")
        return insights
    
    def _generate_executive_summary(self, analysis_results: Dict[str, Any], alerts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate executive summary"""
        summary_metrics = analysis_results.get('summary', {})
        health_score = analysis_results.get('health_score', {})
        
        # Count critical issues
        critical_alerts = len([a for a in alerts if a.get('severity') == 'critical'])
        high_alerts = len([a for a in alerts if a.get('severity') == 'high'])
        
        # Determine overall status
        overall_status = 'excellent'
        if critical_alerts > 0:
            overall_status = 'critical'
        elif high_alerts > 2:
            overall_status = 'concerning'
        elif health_score.get('overall_score', 100) < 70:
            overall_status = 'needs_attention'
        elif health_score.get('overall_score', 100) < 85:
            overall_status = 'good'
        
        return {
            'overall_status': overall_status,
            'health_score': health_score.get('overall_score', 0),
            'total_revenue': summary_metrics.get('total_revenue', 0),
            'total_impressions': summary_metrics.get('total_impressions', 0),
            'average_cpm': summary_metrics.get('average_cpm', 0),
            'critical_issues': critical_alerts,
            'high_priority_issues': high_alerts,
            'key_message': self._generate_key_message(overall_status, summary_metrics, critical_alerts)
        }
    
    def _generate_key_message(self, status: str, metrics: Dict[str, Any], critical_alerts: int) -> str:
        """Generate key executive message"""
        revenue = metrics.get('total_revenue', 0)
        
        if status == 'critical':
            return f"URGENT: {critical_alerts} critical issues detected affecting revenue performance. Immediate action required."
        elif status == 'concerning':
            return f"Multiple performance issues detected. Revenue: ${revenue:,.2f}. Review and optimization needed."
        elif status == 'needs_attention':
            return f"Performance below optimal levels. Revenue: ${revenue:,.2f}. Several opportunities for improvement identified."
        elif status == 'good':
            return f"Solid performance with minor optimization opportunities. Revenue: ${revenue:,.2f}."
        else:
            return f"Excellent performance across all metrics. Revenue: ${revenue:,.2f}. Continue current strategies."
    
    def _generate_key_insights(self, analysis_results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate key insights from analysis"""
        insights = []
        
        # Performance drops insights
        performance_drops = analysis_results.get('performance_drops', [])[:5]
        for drop in performance_drops:
            insights.append({
                'type': 'performance_drop',
                'severity': drop.get('severity', 'medium'),
                'title': f"Revenue Drop: {drop.get('ad_unit', 'Unknown')}",
                'insight': f"{drop.get('metric', 'Revenue')} dropped {abs(drop.get('change_percentage', 0)):.1f}% for {drop.get('ad_unit', 'ad unit')}",
                'impact': 'high' if drop.get('severity') in ['critical', 'high'] else 'medium',
                'data': drop
            })
        
        # Top performers insights
        top_performers = analysis_results.get('top_performers', [])[:3]
        for performer in top_performers:
            insights.append({
                'type': 'top_performer',
                'severity': 'positive',
                'title': f"Top Performer: {performer.get('ad_unit', 'Unknown')}",
                'insight': f"Generating ${performer.get('total_revenue', 0):,.2f} with {performer.get('cpm', 0):.2f} CPM",
                'impact': 'positive',
                'data': performer
            })
        
        # Trend insights
        trends = analysis_results.get('trends', {})
        for trend_name, trend_data in trends.items():
            if isinstance(trend_data, dict) and trend_data.get('significance') == 'significant':
                change_pct = trend_data.get('total_change_percentage', 0)
                if abs(change_pct) > 10:
                    insights.append({
                        'type': 'trend',
                        'severity': 'medium' if change_pct < 0 else 'positive',
                        'title': f"Trend Alert: {trend_name.replace('_', ' ').title()}",
                        'insight': f"Significant {trend_data.get('trend_direction', 'change')} trend: {change_pct:.1f}% change",
                        'impact': 'high' if abs(change_pct) > 20 else 'medium',
                        'data': trend_data
                    })
        
        # Correlation insights
        correlations = analysis_results.get('correlations', {})
        strong_correlations = []
        for metric1, correlations_dict in correlations.items():
            for metric2, corr_value in correlations_dict.items():
                if abs(corr_value) > 0.7:
                    strong_correlations.append({
                        'metric1': metric1,
                        'metric2': metric2,
                        'correlation': corr_value
                    })
        
        if strong_correlations:
            best_corr = max(strong_correlations, key=lambda x: abs(x['correlation']))
            insights.append({
                'type': 'correlation',
                'severity': 'info',
                'title': "Strong Metric Correlation Detected",
                'insight': f"Strong correlation ({best_corr['correlation']:.2f}) between {best_corr['metric1']} and {best_corr['metric2']}",
                'impact': 'medium',
                'data': best_corr
            })
        
        return insights[:10]  # Limit to top 10 insights
    
    def _generate_recommendations(self, analysis_results: Dict[str, Any], alerts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate actionable recommendations"""
        recommendations = []
        
        # Recommendations based on performance drops
        critical_drops = [a for a in alerts if a.get('type') == 'performance_drop' and a.get('severity') == 'critical']
        for drop_alert in critical_drops[:3]:
            drop_data = drop_alert.get('data', {})
            ad_unit = drop_data.get('ad_unit', 'Unknown')
            metric = drop_data.get('metric', 'Unknown metric')
            
            rec = {
                'priority': 'critical',
                'category': 'performance_recovery',
                'title': f"Immediate Action: Investigate {ad_unit}",
                'description': f"Urgent investigation needed for {metric} drop in {ad_unit}",
                'actions': [
                    f"Review ad placement and targeting for {ad_unit}",
                    f"Check for technical issues affecting ad serving",
                    f"Analyze competitor activity in same placement",
                    f"Consider adjusting floor prices if fill rate is affected"
                ],
                'expected_impact': 'High - Potential revenue recovery',
                'timeframe': 'Immediate (within 24 hours)',
                'data': drop_data
            }
            recommendations.append(rec)
        
        # Recommendations based on top performers
        top_performers = analysis_results.get('top_performers', [])[:2]
        if top_performers:
            best_performer = top_performers[0]
            recommendations.append({
                'priority': 'high',
                'category': 'optimization',
                'title': f"Scale Success Strategy from {best_performer.get('ad_unit', 'top performer')}",
                'description': f"Replicate successful strategies from highest performing ad unit",
                'actions': [
                    f"Analyze targeting and placement strategies of {best_performer.get('ad_unit')}",
                    "Identify similar ad units for strategy replication",
                    "Implement similar floor price and optimization settings",
                    "Monitor performance after implementing changes"
                ],
                'expected_impact': f"Medium-High - Potential revenue increase based on ${best_performer.get('total_revenue', 0):,.2f} performance",
                'timeframe': 'Within 1 week',
                'data': best_performer
            })
        
        # Recommendations based on underperformers
        underperformers = analysis_results.get('underperformers', [])[:3]
        for underperformer in underperformers:
            issues = underperformer.get('issues', [])
            recommendations.append({
                'priority': 'medium',
                'category': 'improvement',
                'title': f"Optimize {underperformer.get('ad_unit', 'underperforming unit')}",
                'description': f"Address identified issues: {', '.join(issues) if issues else 'General optimization needed'}",
                'actions': self._generate_optimization_actions(underperformer, issues),
                'expected_impact': 'Medium - Performance improvement',
                'timeframe': 'Within 2 weeks',
                'data': underperformer
            })
        
        # Fill rate recommendations
        summary = analysis_results.get('summary', {})
        if summary.get('average_fill_rate', 100) < 80:
            recommendations.append({
                'priority': 'high',
                'category': 'fill_rate',
                'title': "Improve Overall Fill Rate",
                'description': f"Average fill rate ({summary.get('average_fill_rate', 0):.1f}%) is below optimal levels",
                'actions': [
                    "Review and adjust floor prices - they may be too high",
                    "Expand demand partner integrations",
                    "Analyze unfilled impression patterns by time and geography",
                    "Consider implementing header bidding optimization"
                ],
                'expected_impact': 'High - Significant revenue increase potential',
                'timeframe': 'Within 1-2 weeks',
                'data': {'current_fill_rate': summary.get('average_fill_rate', 0)}
            })
        
        # Trend-based recommendations
        trends = analysis_results.get('trends', {})
        revenue_trend = trends.get('revenue_trend', {})
        if revenue_trend.get('trend_direction') == 'decreasing' and revenue_trend.get('significance') == 'significant':
            recommendations.append({
                'priority': 'high',
                'category': 'trend_reversal',
                'title': "Address Declining Revenue Trend",
                'description': f"Revenue showing significant declining trend ({revenue_trend.get('total_change_percentage', 0):.1f}% change)",
                'actions': [
                    "Conduct comprehensive market analysis",
                    "Review seasonal factors and adjust strategies",
                    "Analyze competitive landscape changes",
                    "Implement dynamic pricing strategies"
                ],
                'expected_impact': 'High - Trend reversal potential',
                'timeframe': 'Within 2-3 weeks',
                'data': revenue_trend
            })
        
        return sorted(recommendations, key=lambda x: {'critical': 3, 'high': 2, 'medium': 1}.get(x['priority'], 0), reverse=True)
    
    def _generate_optimization_actions(self, unit_data: Dict[str, Any], issues: List[str]) -> List[str]:
        """Generate specific optimization actions for an ad unit"""
        actions = []
        
        if 'Low fill rate' in issues:
            actions.extend([
                "Lower floor prices to increase fill rate",
                "Add more demand partners to increase competition",
                "Check ad unit size and format preferences"
            ])
        
        if 'Low click-through rate' in issues:
            actions.extend([
                "Review ad creative quality and relevance",
                "Optimize ad placement positioning",
                "A/B test different ad formats"
            ])
        
        if 'Low revenue generation' in issues:
            actions.extend([
                "Increase traffic quality through better targeting",
                "Optimize ad unit sizes and formats",
                "Implement real-time bidding optimizations"
            ])
        
        if not actions:  # Default actions if no specific issues identified
            actions = [
                "Conduct comprehensive performance audit",
                "Review targeting and placement strategies",
                "Compare with top-performing similar units",
                "Test different optimization approaches"
            ]
        
        return actions
    
    def _identify_optimization_opportunities(self, analysis_results: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify specific optimization opportunities"""
        opportunities = []
        
        # CPM optimization opportunities
        top_performers = analysis_results.get('top_performers', [])
        if top_performers:
            avg_cpm = np.mean([p.get('cpm', 0) for p in top_performers if p.get('cpm', 0) > 0])
            
            underperformers = analysis_results.get('underperformers', [])
            for unit in underperformers:
                unit_cpm = unit.get('total_revenue', 0) / unit.get('total_impressions', 1) * 1000
                if unit_cpm < avg_cpm * 0.7:  # 30% below average
                    opportunities.append({
                        'type': 'cpm_optimization',
                        'ad_unit': unit.get('ad_unit'),
                        'current_cpm': unit_cpm,
                        'target_cpm': avg_cpm,
                        'potential_increase': f"{((avg_cpm - unit_cpm) / unit_cpm * 100):.1f}%",
                        'estimated_revenue_impact': (avg_cpm - unit_cpm) * unit.get('total_impressions', 0) / 1000
                    })
        
        # Fill rate opportunities
        summary = analysis_results.get('summary', {})
        avg_fill_rate = summary.get('average_fill_rate', 100)
        if avg_fill_rate < 90:
            opportunities.append({
                'type': 'fill_rate_improvement',
                'current_fill_rate': avg_fill_rate,
                'target_fill_rate': 90,
                'potential_impression_increase': f"{((90 - avg_fill_rate) / avg_fill_rate * 100):.1f}%",
                'estimated_revenue_impact': summary.get('total_revenue', 0) * (90 - avg_fill_rate) / avg_fill_rate
            })
        
        return opportunities
    
    def _assess_risks(self, analysis_results: Dict[str, Any], alerts: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Assess risks and potential issues"""
        risks = {
            'high_risk_items': [],
            'medium_risk_items': [],
            'risk_score': 0,
            'risk_level': 'low'
        }
        
        # Critical alert risks
        critical_alerts = [a for a in alerts if a.get('severity') == 'critical']
        for alert in critical_alerts:
            risks['high_risk_items'].append({
                'type': 'critical_performance_drop',
                'description': alert.get('title', 'Critical performance issue'),
                'impact': 'Revenue loss and potential long-term damage',
                'mitigation': 'Immediate investigation and corrective action required'
            })
        
        # Trend risks
        trends = analysis_results.get('trends', {})
        for trend_name, trend_data in trends.items():
            if isinstance(trend_data, dict):
                if (trend_data.get('trend_direction') == 'decreasing' and 
                    trend_data.get('significance') == 'significant' and
                    abs(trend_data.get('total_change_percentage', 0)) > 20):
                    
                    risks['medium_risk_items'].append({
                        'type': 'negative_trend',
                        'description': f"Declining {trend_name.replace('_', ' ')} trend",
                        'impact': 'Continued revenue decline if not addressed',
                        'mitigation': 'Strategic review and optimization needed'
                    })
        
        # Calculate risk score
        risk_score = len(critical_alerts) * 30 + len(risks['medium_risk_items']) * 15
        risks['risk_score'] = min(100, risk_score)
        
        if risk_score >= 60:
            risks['risk_level'] = 'high'
        elif risk_score >= 30:
            risks['risk_level'] = 'medium'
        
        return risks
    
    def _generate_benchmarks(self, analysis_results: Dict[str, Any]) -> Dict[str, Any]:
        """Generate performance benchmarks"""
        summary = analysis_results.get('summary', {})
        top_performers = analysis_results.get('top_performers', [])
        
        benchmarks = {
            'current_performance': {
                'average_cpm': summary.get('average_cpm', 0),
                'average_fill_rate': summary.get('average_fill_rate', 0),
                'average_ctr': summary.get('average_ctr', 0),
                'total_revenue': summary.get('total_revenue', 0)
            },
            'top_performer_benchmarks': {},
            'industry_benchmarks': {
                'cpm_range': {'min': 1.0, 'max': 15.0, 'target': 5.0},
                'fill_rate_target': 85.0,
                'ctr_range': {'min': 0.5, 'max': 3.0, 'target': 1.5}
            }
        }
        
        if top_performers:
            benchmarks['top_performer_benchmarks'] = {
                'best_cpm': max([p.get('cpm', 0) for p in top_performers]),
                'best_fill_rate': max([p.get('average_fill_rate', 0) for p in top_performers]),
                'best_ctr': max([p.get('average_ctr', 0) for p in top_performers])
            }
        
        return benchmarks
    
    def _generate_action_items(self, analysis_results: Dict[str, Any], alerts: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate specific action items with timelines"""
        action_items = []
        
        # Immediate actions (24 hours)
        critical_alerts = [a for a in alerts if a.get('severity') == 'critical']
        for alert in critical_alerts[:3]:
            action_items.append({
                'priority': 'immediate',
                'timeframe': '24 hours',
                'action': f"Investigate and resolve: {alert.get('title', 'Critical issue')}",
                'owner': 'Ad Operations Team',
                'status': 'pending',
                'alert_id': alert.get('id')
            })
        
        # Short-term actions (1 week)
        top_performers = analysis_results.get('top_performers', [])
        if top_performers:
            action_items.append({
                'priority': 'high',
                'timeframe': '1 week',
                'action': f"Analyze and replicate success factors from {top_performers[0].get('ad_unit', 'top performer')}",
                'owner': 'Revenue Optimization Team',
                'status': 'pending'
            })
        
        # Medium-term actions (2-4 weeks)
        summary = analysis_results.get('summary', {})
        if summary.get('average_fill_rate', 100) < 85:
            action_items.append({
                'priority': 'medium',
                'timeframe': '2-4 weeks',
                'action': "Implement fill rate optimization strategy",
                'owner': 'Technical Team',
                'status': 'pending'
            })
        
        return action_items
    
    def export_analysis(self, file_id: str, format_type: str = 'excel') -> Optional[str]:
        """
        Export analysis results to various formats
        
        Args:
            file_id: File identifier
            format_type: Export format ('excel', 'pdf', 'csv')
            
        Returns:
            Path to exported file or None if failed
        """
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            if format_type == 'excel':
                return self._export_to_excel(file_id, timestamp)
            elif format_type == 'csv':
                return self._export_to_csv(file_id, timestamp)
            elif format_type == 'pdf':
                return self._export_to_pdf(file_id, timestamp)
            else:
                logger.error(f"Unsupported export format: {format_type}")
                return None
                
        except Exception as e:
            logger.error(f"Error exporting analysis: {str(e)}")
            return None
    
    def _export_to_excel(self, file_id: str, timestamp: str) -> Optional[str]:
        """Export to Excel format with multiple sheets"""
        try:
            export_path = self.exports_dir / f"analysis_report_{file_id}_{timestamp}.xlsx"
            
            # Load analysis data (this would come from stored analysis results)
            # For now, create a sample structure
            
            with pd.ExcelWriter(export_path, engine='xlsxwriter') as writer:
                workbook = writer.book
                
                # Define formats
                header_format = workbook.add_format({
                    'bold': True,
                    'text_wrap': True,
                    'valign': 'top',
                    'fg_color': '#D7E4BC',
                    'border': 1
                })
                
                # Summary sheet
                summary_data = {
                    'Metric': ['Total Revenue', 'Total Impressions', 'Average CPM', 'Average Fill Rate', 'Average CTR'],
                    'Value': ['$0.00', '0', '$0.00', '0%', '0%'],
                    'Status': ['Good', 'Good', 'Good', 'Good', 'Good']
                }
                summary_df = pd.DataFrame(summary_data)
                summary_df.to_excel(writer, sheet_name='Executive Summary', index=False)
                
                # Format the summary sheet
                summary_sheet = writer.sheets['Executive Summary']
                for col_num, value in enumerate(summary_df.columns.values):
                    summary_sheet.write(0, col_num, value, header_format)
                
                # Alerts sheet
                alerts_data = {
                    'Alert Type': ['Performance Drop', 'Anomaly'],
                    'Severity': ['Critical', 'High'],
                    'Ad Unit': ['Sample Unit 1', 'Sample Unit 2'],
                    'Description': ['Revenue dropped by 25%', 'Unusual traffic pattern'],
                    'Date': [datetime.now().strftime('%Y-%m-%d')] * 2
                }
                alerts_df = pd.DataFrame(alerts_data)
                alerts_df.to_excel(writer, sheet_name='Alerts', index=False)
                
                # Recommendations sheet
                recommendations_data = {
                    'Priority': ['Critical', 'High', 'Medium'],
                    'Category': ['Performance Recovery', 'Optimization', 'Improvement'],
                    'Title': ['Investigate Sample Unit 1', 'Scale Success Strategy', 'Optimize Underperformers'],
                    'Description': ['Urgent investigation needed', 'Replicate top performer strategy', 'Address performance issues'],
                    'Timeframe': ['24 hours', '1 week', '2 weeks']
                }
                rec_df = pd.DataFrame(recommendations_data)
                rec_df.to_excel(writer, sheet_name='Recommendations', index=False)
            
            logger.info(f"Excel export completed: {export_path}")
            return str(export_path)
            
        except Exception as e:
            logger.error(f"Error exporting to Excel: {str(e)}")
            return None
    
    def _export_to_csv(self, file_id: str, timestamp: str) -> Optional[str]:
        """Export to CSV format"""
        try:
            export_path = self.exports_dir / f"analysis_summary_{file_id}_{timestamp}.csv"
            
            # Create summary CSV
            summary_data = {
                'metric': ['total_revenue', 'total_impressions', 'average_cpm', 'average_fill_rate'],
                'value': [0, 0, 0, 0],
                'status': ['good', 'good', 'good', 'good']
            }
            
            df = pd.DataFrame(summary_data)
            df.to_csv(export_path, index=False)
            
            logger.info(f"CSV export completed: {export_path}")
            return str(export_path)
            
        except Exception as e:
            logger.error(f"Error exporting to CSV: {str(e)}")
            return None
    
    def _export_to_pdf(self, file_id: str, timestamp: str) -> Optional[str]:
        """Export to PDF format (placeholder - would need additional libraries)"""
        logger.info("PDF export requested - would require additional PDF generation library")
        return None
    
    def generate_charts(self, analysis_results: Dict[str, Any]) -> Dict[str, str]:
        """
        Generate charts for visualization
        
        Args:
            analysis_results: Analysis results data
            
        Returns:
            Dictionary mapping chart names to file paths
        """
        charts = {}
        
        try:
            # Revenue trend chart
            trends = analysis_results.get('trends', {})
            revenue_trend = trends.get('revenue_trend', {})
            
            if revenue_trend:
                fig = go.Figure()
                fig.add_trace(go.Scatter(
                    x=['Day 1', 'Day 2', 'Day 3', 'Day 4', 'Day 5'],
                    y=[100, 105, 95, 110, 120],
                    mode='lines+markers',
                    name='Revenue Trend'
                ))
                fig.update_layout(title='Revenue Trend Over Time')
                
                chart_path = self.exports_dir / f"revenue_trend_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
                fig.write_html(str(chart_path))
                charts['revenue_trend'] = str(chart_path)
            
        except Exception as e:
            logger.error(f"Error generating charts: {str(e)}")
        
        return charts