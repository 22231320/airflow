# Ad Performance Analysis System

A comprehensive automated ad performance analysis system that accepts Google Ad Manager CSV reports and provides intelligent insights about performance drops, increases, and optimization opportunities.

## Features

### 🚀 Core Functionality
- **CSV File Upload & Processing**: Drag-and-drop interface for Google Ad Manager CSV reports
- **Automated Data Validation**: Validates file structure, size, and required columns
- **Performance Analysis**: Detects drops, increases, anomalies, and trends
- **Smart Alerts**: Severity-based alert system (Critical, High, Medium, Low)
- **Actionable Insights**: AI-powered recommendations and optimization opportunities
- **Interactive Dashboard**: Real-time visualization of key metrics and trends
- **Export Capabilities**: Excel, CSV, and PDF export options

### 📊 Analysis Capabilities

#### Performance Drop Detection
- Revenue drops > 10% day-over-day
- Fill rate decreases > 5%
- CTR drops > 15%
- Impression volume decreases > 20%
- Unfilled impression spikes > 25%

#### Performance Increase Detection
- Revenue increases > 15%
- Fill rate improvements > 5%
- CTR improvements > 10%
- New high-performing ad units

#### Anomaly Detection
- Statistical outlier detection using Isolation Forest
- Z-score analysis for unusual patterns
- Time-based pattern recognition
- Device and geographic anomalies

### 🎯 Key Metrics Tracked
- Total Revenue
- Total Impressions (Code Served Count)
- Fill Rate
- Click-Through Rate (CTR)
- Cost Per Mille (CPM)
- Unfilled Impressions
- Ad Requests

## Installation

### Prerequisites
- Python 3.8+
- pip package manager

### Setup

1. **Clone or navigate to the project directory:**
```bash
cd /workspace/ad_performance_system
```

2. **Install dependencies:**
```bash
pip install -r requirements.txt
```

3. **Create necessary directories:**
```bash
mkdir -p logs data/uploads data/processed data/exports data/alerts
```

4. **Run the application:**
```bash
python app.py
```

5. **Access the dashboard:**
Open your browser and navigate to `http://localhost:5000`

## Usage

### 1. Upload CSV File
- Drag and drop your Google Ad Manager CSV report onto the upload area
- Or click to select a file from your computer
- Supported formats: CSV files up to 100MB

### 2. Required CSV Columns
Your CSV file must contain these columns:
- `Ad unit` - Ad unit name/ID
- `Date` - Date range
- `Total code served count` - Impressions
- `Unfilled impressions` - Unfilled ad requests
- `Total revenue` - Revenue in USD or local currency
- `Total CTR` - Click-through rate
- `Total ad requests` - Total ad requests
- `Total fill rate` - Fill rate percentage

### 3. Optional Columns (Enhanced Analysis)
- `CPM` - Cost per mille
- `CPC` - Cost per click
- `Viewability rate` - Ad viewability
- `Country` - Geographic data
- `Device category` - Device type
- `Ad size` - Ad dimensions

### 4. Analysis Results
After upload, the system automatically:
- Validates and processes your data
- Performs comprehensive analysis
- Generates alerts and insights
- Creates interactive visualizations
- Provides actionable recommendations

## Dashboard Overview

### Executive Summary
- **Health Score**: Overall system performance (0-100%)
- **Total Revenue**: Cumulative revenue across all ad units
- **Total Impressions**: Total ad impressions served
- **Average CPM**: Revenue per thousand impressions

### Critical Alerts
Real-time alerts with severity levels:
- 🔴 **Critical**: >30% drop in key metrics
- 🟠 **High**: 20-30% drop
- 🟡 **Medium**: 10-20% drop
- 🟢 **Low**: 5-10% drop

### Key Insights
- Performance drop analysis
- Top performer identification
- Trend analysis
- Correlation insights

### Recommendations
Prioritized action items with:
- **Priority Level**: Critical, High, Medium, Low
- **Category**: Performance Recovery, Optimization, Improvement
- **Timeframe**: Immediate, 1 week, 2-4 weeks
- **Expected Impact**: Potential revenue impact

## Configuration

The system is configurable via `config/config.yaml`:

### Alert Thresholds
```yaml
alert_thresholds:
  revenue_drop_critical: -30  # %
  revenue_drop_high: -20
  fill_rate_drop_critical: -15
  ctr_drop_critical: -25
```

### Analysis Settings
```yaml
analysis:
  min_comparison_days: 2
  seasonal_analysis_weeks: 4
  anomaly_detection_sensitivity: 0.95
```

### Dashboard Settings
```yaml
dashboard:
  top_performers_limit: 10
  health_score_weights:
    revenue_weight: 0.4
    fill_rate_weight: 0.3
    ctr_weight: 0.2
```

## API Endpoints

### File Upload
```
POST /api/upload
Content-Type: multipart/form-data
```

### Analysis
```
POST /api/analyze/{file_id}
Content-Type: application/json
```

### Dashboard Data
```
GET /api/dashboard/{file_id}
```

### Export
```
POST /api/export/{file_id}
Content-Type: application/json
Body: {"format": "excel|csv|pdf"}
```

### Alerts
```
GET /api/alerts/{file_id}
```

## Example Analysis Output

### Sample Performance Analysis Report

```markdown
## Performance Analysis Report - December 14, 2024

### 🚨 Critical Alerts
- **JJ_Jagran_Inter_Mob_New_JJT**: Revenue dropped 24.5% (-$27.86)
- **JJ_esakal_Inter_R_New_III_JJT**: Revenue declined 32.7% (-$28.46)

### 📈 Top Performers
- **JJ_moneycontrol_Inter_AMP_JJT**: Revenue increased 31% (+$80.58)
- **news18_Inter_AMP_JJT_New_II**: Revenue grew 25.7% (+$35.70)

### 🎯 Recommendations
1. **Immediate Action**: Investigate Jagran mobile unit - CTR dropped from 17.82% to 12.61%
2. **Optimization**: Replicate MoneyControl success strategy across similar units
3. **Monitoring**: Watch News18 Regional performance trends
```

## Data Security & Privacy

- Files are processed locally and stored temporarily
- No data is transmitted to external services
- Automatic cleanup of old processed files
- Configurable data retention policies

## Troubleshooting

### Common Issues

**File Upload Fails**
- Check file size (max 100MB)
- Verify CSV format
- Ensure required columns are present

**Analysis Errors**
- Verify date column format
- Check for missing or invalid data
- Ensure numeric columns contain valid numbers

**Performance Issues**
- For large files, increase `chunk_size` in config
- Monitor system memory usage
- Consider processing in smaller batches

### Error Messages

| Error | Cause | Solution |
|-------|-------|----------|
| "Missing required columns" | CSV missing essential columns | Add required columns to CSV |
| "File size exceeds limit" | File too large | Split file or increase limit in config |
| "Invalid date format" | Date column format issue | Use YYYY-MM-DD format |
| "Analysis failed" | Data processing error | Check data quality and format |

## Advanced Features

### Predictive Analytics
- Revenue forecasting using historical trends
- Seasonal adjustment recommendations
- Market trend correlation analysis

### Competitive Analysis
- Benchmark against industry standards
- Market share impact assessment
- Pricing optimization suggestions

### Integration Capabilities
- Google Ad Manager API integration (future)
- Real-time data synchronization
- Custom webhook notifications
- Third-party analytics platforms

## Development

### Project Structure
```
ad_performance_system/
├── app.py                  # Main Flask application
├── config/
│   └── config.yaml        # Configuration file
├── app/
│   ├── models/            # Data models
│   ├── services/          # Business logic services
│   ├── utils/             # Utility functions
│   └── templates/         # HTML templates
├── data/                  # Data storage
├── tests/                 # Test files
└── requirements.txt       # Python dependencies
```

### Key Services

1. **FileProcessor**: Handles CSV upload and data cleaning
2. **PerformanceAnalyzer**: Core analysis algorithms
3. **AlertManager**: Alert generation and management
4. **InsightsGenerator**: Recommendations and export functionality

### Adding New Features

1. Create new service in `app/services/`
2. Add configuration options to `config.yaml`
3. Update API endpoints in `app.py`
4. Add frontend components to templates
5. Write tests for new functionality

## Performance Metrics

The system has been designed to handle:
- **File Size**: Up to 100MB CSV files
- **Records**: 1M+ ad performance records
- **Processing Time**: <30 seconds for typical datasets
- **Concurrent Users**: 10+ simultaneous analyses

## Support

For issues, feature requests, or questions:
1. Check the troubleshooting section
2. Review configuration options
3. Examine log files in `logs/` directory
4. Contact system administrator

## Future Enhancements

- [ ] Real-time data streaming
- [ ] Machine learning predictions
- [ ] Advanced visualization options
- [ ] Mobile application
- [ ] Multi-language support
- [ ] Advanced export formats
- [ ] Integration with more ad platforms

---

**Version**: 1.0.0  
**Last Updated**: December 2024  
**License**: MIT