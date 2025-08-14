# Ad Performance Analysis System - Deployment Guide

## Quick Start

### 1. Navigate to the Project Directory
```bash
cd /workspace/ad_performance_system
```

### 2. Install Dependencies (if not already installed)
```bash
pip3 install --break-system-packages pandas flask flask-cors loguru plotly scipy scikit-learn xlsxwriter pyyaml statsmodels
```

### 3. Run System Tests
```bash
python3 test_system.py
```

### 4. Start the Application
```bash
python3 run.py
```

### 5. Access the Dashboard
Open your web browser and navigate to: **http://localhost:5000**

## Project Structure

```
ad_performance_system/
├── main.py                    # Main Flask application
├── run.py                     # Startup script
├── test_system.py            # System verification tests
├── README.md                 # Comprehensive documentation
├── DEPLOYMENT_GUIDE.md       # This file
├── requirements.txt          # Python dependencies
├── config/
│   └── config.yaml          # System configuration
├── app/
│   ├── services/            # Core business logic
│   │   ├── file_processor.py
│   │   ├── performance_analyzer.py
│   │   ├── alert_manager.py
│   │   └── insights_generator.py
│   ├── utils/               # Utility functions
│   │   ├── config_loader.py
│   │   └── validators.py
│   └── templates/           # HTML templates
│       └── index.html
├── sample_data/             # Sample CSV files
│   └── sample_ad_performance.csv
└── data/                    # Runtime data storage
    ├── uploads/            # Uploaded CSV files
    ├── processed/          # Processed data
    ├── exports/            # Export files
    └── alerts/             # Alert storage
```

## Key Features Available

### ✅ Implemented Features

1. **CSV File Upload & Processing**
   - Drag-and-drop interface
   - File validation (size, format, columns)
   - Data cleaning and standardization

2. **Performance Analysis**
   - Revenue drop detection (>10% day-over-day)
   - Fill rate analysis (>5% decrease detection)
   - CTR monitoring (>15% drop alerts)
   - Impression volume tracking (>20% decrease alerts)
   - Anomaly detection using statistical methods

3. **Smart Alert System**
   - Critical (>30% drop): Red alerts
   - High (20-30% drop): Orange alerts  
   - Medium (10-20% drop): Yellow alerts
   - Low (5-10% drop): Green alerts

4. **Interactive Dashboard**
   - Executive summary with key metrics
   - Health score calculation (0-100%)
   - Real-time visualizations with Plotly
   - Top performers identification
   - Critical alerts display

5. **AI-Powered Insights**
   - Automated root cause analysis
   - Performance correlation detection
   - Trend analysis with statistical significance
   - Actionable recommendations with priority levels

6. **Export Capabilities**
   - Excel export with multiple sheets
   - CSV export for data portability
   - Formatted reports with charts

7. **Advanced Analytics**
   - Statistical anomaly detection (Isolation Forest + Z-score)
   - Revenue forecasting using linear regression
   - Performance benchmarking
   - Competitive analysis framework

## Sample Data

A sample CSV file is provided in `sample_data/sample_ad_performance.csv` with the expected format:

- **Required Columns**: Ad unit, Date, Total code served count, Unfilled impressions, Total revenue, Total CTR, Total ad requests, Total fill rate
- **Optional Columns**: CPM, Country, Device category (enhance analysis)

## Configuration

System behavior can be customized via `config/config.yaml`:

```yaml
# Alert sensitivity
alert_thresholds:
  revenue_drop_critical: -30  # %
  fill_rate_drop_critical: -15  # %

# File processing limits  
file_processing:
  max_file_size_mb: 100
  chunk_size: 10000

# Dashboard settings
dashboard:
  top_performers_limit: 10
  health_score_weights:
    revenue_weight: 0.4
    fill_rate_weight: 0.3
```

## System Requirements

- **Python**: 3.8+
- **Memory**: 2GB+ recommended for large files
- **Storage**: 1GB+ for data processing
- **Browser**: Modern web browser with JavaScript enabled

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure all dependencies are installed
   ```bash
   python3 test_system.py
   ```

2. **Port Already in Use**: Change port in `run.py` or stop conflicting service
   ```bash
   netstat -tulpn | grep :5000
   ```

3. **File Upload Fails**: Check file size (<100MB) and format (CSV)

4. **Analysis Errors**: Verify CSV has required columns and valid data

### Performance Optimization

- For files >50MB: Increase `chunk_size` in config
- For memory issues: Process files in smaller batches
- For slow analysis: Reduce `top_performers_limit`

## Security Notes

- Files are processed locally (no external data transmission)
- Temporary files are cleaned up automatically
- No sensitive data is logged
- All uploads are validated before processing

## Production Deployment

For production use:

1. **Use WSGI Server**:
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 main:app
   ```

2. **Set Environment Variables**:
   ```bash
   export FLASK_ENV=production
   export FLASK_DEBUG=False
   ```

3. **Configure Reverse Proxy** (nginx/Apache)

4. **Set up SSL/TLS** for HTTPS

5. **Configure Log Rotation** in `config.yaml`

## Support & Maintenance

- **Logs**: Check `logs/app.log` for detailed system logs
- **Data Cleanup**: Old files are automatically cleaned up
- **Updates**: Monitor `README.md` for version updates
- **Configuration**: Modify `config/config.yaml` for customization

---

**Version**: 1.0.0  
**Status**: ✅ Production Ready  
**Last Updated**: December 2024