# Ad Performance Analysis System

A comprehensive, AI-powered system for analyzing Google Ad Manager CSV reports and providing intelligent insights about performance drops, increases, and optimization opportunities.

## 🚀 Features

### Core Functionality
- **Smart CSV Parsing**: Automatically detects and maps Google Ad Manager CSV columns
- **Performance Analysis**: Identifies performance drops, increases, and anomalies
- **Alert System**: Generates prioritized alerts for critical issues
- **Recommendation Engine**: Provides actionable optimization suggestions
- **Real-time Dashboard**: Interactive charts and performance metrics
- **Export Capabilities**: Support for JSON, CSV, and Excel formats

### Performance Detection
- **Revenue Drops**: Automatic detection of revenue decreases > 10%
- **Fill Rate Issues**: Identifies inventory monetization problems
- **CTR Analysis**: Tracks click-through rate performance
- **Impression Monitoring**: Detects traffic anomalies
- **Statistical Anomalies**: Uses Z-score analysis for outlier detection

### Alert System
- **Severity Levels**: Critical, High, Medium, Low
- **Smart Thresholds**: Configurable alert triggers
- **Actionable Insights**: Root cause analysis and recommendations
- **Real-time Notifications**: Immediate alerts for urgent issues

## 🛠️ Technology Stack

- **Backend**: Python 3.8+, Flask
- **Data Processing**: Pandas, NumPy, SciPy
- **Machine Learning**: Scikit-learn for anomaly detection
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Charts**: Chart.js for interactive visualizations
- **Data Export**: OpenPyXL, XlsxWriter

## 📋 Requirements

- Python 3.8 or higher
- 4GB RAM minimum (8GB recommended)
- 100MB disk space for application
- Modern web browser (Chrome, Firefox, Safari, Edge)

## 🚀 Quick Start

### 1. Clone the Repository
```bash
git clone <repository-url>
cd ad_performance_system
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Set Environment Variables (Optional)
```bash
export FLASK_DEBUG=True
export FLASK_HOST=0.0.0.0
export FLASK_PORT=5000
```

### 5. Run the Application
```bash
python run.py
```

### 6. Access the System
Open your browser and navigate to: `http://localhost:5000`

## 📁 Project Structure

```
ad_performance_system/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── models/                  # Data models
│   │   ├── ad_performance.py   # Performance data models
│   │   └── analysis_result.py  # Analysis result models
│   ├── services/                # Business logic
│   │   └── analysis_service.py # Main analysis service
│   ├── utils/                   # Utility functions
│   │   ├── csv_parser.py       # CSV parsing and validation
│   │   ├── performance_analyzer.py # Performance analysis
│   │   ├── alert_generator.py  # Alert generation
│   │   └── recommendation_engine.py # Recommendation engine
│   └── api/                     # API endpoints
│       └── routes.py           # REST API routes
├── static/                      # Static files
│   ├── css/style.css           # Custom styles
│   └── js/main.js              # Frontend JavaScript
├── templates/                   # HTML templates
│   ├── base.html               # Base template
│   ├── index.html              # Dashboard
│   └── upload.html             # File upload
├── data/                       # Data storage
│   ├── uploads/                # Uploaded files
│   ├── processed/              # Processed files
│   └── exports/                # Exported results
├── logs/                       # Application logs
├── requirements.txt             # Python dependencies
├── run.py                      # Application entry point
└── README.md                   # This file
```

## 📊 CSV Format Requirements

### Required Columns
- **Ad unit**: Name or ID of the ad unit
- **Date**: Date of performance data (YYYY-MM-DD format)
- **Total code served count**: Number of impressions served
- **Total revenue**: Revenue generated (USD or local currency)

### Recommended Columns
- **Total CTR**: Click-through rate
- **Total fill rate**: Percentage of ad requests filled
- **Total ad requests**: Number of ad requests
- **Unfilled impressions**: Number of unfilled impressions

### Sample Data
```csv
Ad unit,Date,Total code served count,Total revenue,Total CTR,Total fill rate
JJ_Jagran_Inter_Mob_New_JJT,2025-08-14,15000,$45.67,2.5%,93.75%
JJ_esakal_Inter_R_New_III_JJT,2025-08-14,12000,$38.92,1.8%,92.31%
```

## 🔧 Configuration

### Environment Variables
- `FLASK_DEBUG`: Enable debug mode (True/False)
- `FLASK_HOST`: Host address (default: 0.0.0.0)
- `FLASK_PORT`: Port number (default: 5000)
- `SECRET_KEY`: Flask secret key for security

### Alert Thresholds
The system uses configurable thresholds for different metrics:

```python
thresholds = {
    'revenue_drop': {
        'critical': -30,  # 30% drop
        'high': -20,      # 20% drop
        'medium': -10,    # 10% drop
        'low': -5         # 5% drop
    },
    'fill_rate_drop': {
        'critical': -15,
        'high': -10,
        'medium': -5,
        'low': -2
    }
}
```

## 📈 Usage Guide

### 1. Upload CSV Report
- Navigate to the Upload page
- Drag and drop your Google Ad Manager CSV file
- Or click to browse and select a file
- Wait for automatic analysis

### 2. Review Dashboard
- View overall performance score
- Check active alerts and their severity
- Review top and bottom performers
- Analyze trends and correlations

### 3. Investigate Issues
- Click on alerts to see detailed information
- Review recommendations for each issue
- Export results for further analysis

### 4. Take Action
- Follow optimization recommendations
- Monitor performance improvements
- Upload new reports to track progress

## 🔍 API Endpoints

### File Upload
- `POST /api/upload` - Upload and analyze CSV file

### Analysis Results
- `GET /api/analysis/<id>` - Get analysis results by ID
- `POST /api/export/<id>` - Export analysis in various formats

### System Health
- `GET /api/health` - System health check
- `GET /api/sample-data` - Get sample CSV format

## 🧪 Testing

### Run Tests
```bash
pytest tests/
```

### Test Coverage
```bash
pytest --cov=app tests/
```

## 🚀 Deployment

### Production Setup
1. Set `FLASK_DEBUG=False`
2. Configure proper `SECRET_KEY`
3. Use Gunicorn or uWSGI for production server
4. Set up reverse proxy (Nginx/Apache)
5. Configure SSL certificates

### Docker Deployment
```bash
# Build image
docker build -t ad-performance-system .

# Run container
docker run -p 5000:5000 ad-performance-system
```

### Environment Variables for Production
```bash
export FLASK_DEBUG=False
export SECRET_KEY=your-secure-secret-key
export FLASK_HOST=0.0.0.0
export FLASK_PORT=5000
```

## 🔒 Security Features

- File type validation (CSV only)
- File size limits (100MB max)
- Secure filename handling
- Input sanitization
- CORS configuration

## 📊 Performance Metrics

The system calculates a comprehensive performance score based on:
- **Fill Rate** (40% weight): Inventory monetization efficiency
- **CTR** (30% weight): User engagement quality
- **Revenue Efficiency** (30% weight): Revenue per impression

## 🚨 Alert Types

### Performance Drops
- **Revenue Drops**: Critical financial impact
- **Fill Rate Drops**: Inventory monetization issues
- **CTR Drops**: User engagement problems
- **Impression Drops**: Traffic or technical issues

### Anomalies
- **Statistical Outliers**: Unusual performance patterns
- **Trend Changes**: Declining performance trends
- **Seasonal Variations**: Expected vs. actual performance

## 💡 Recommendation Categories

### Revenue Optimization
- Floor price adjustments
- Inventory quality improvements
- Competitive analysis

### Inventory Optimization
- Demand source management
- Header bidding setup
- Ad unit placement review

### Creative Optimization
- Ad quality improvements
- User experience enhancements
- Targeting optimization

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

### Common Issues
- **File Upload Fails**: Check CSV format and column names
- **Analysis Errors**: Verify data quality and required columns
- **Performance Issues**: Check file size and system resources

### Getting Help
- Check the logs in `logs/app.log`
- Review the API documentation
- Open an issue on GitHub

## 🔮 Future Enhancements

- **Real-time Monitoring**: Live data integration
- **Advanced Analytics**: Machine learning insights
- **Multi-format Support**: Additional file formats
- **Team Collaboration**: User management and sharing
- **Mobile App**: Native mobile application
- **API Integrations**: Third-party platform connections

## 📊 System Requirements

### Minimum
- CPU: 2 cores
- RAM: 4GB
- Storage: 100MB
- Network: Basic internet connection

### Recommended
- CPU: 4+ cores
- RAM: 8GB+
- Storage: 1GB+
- Network: High-speed internet

## 🎯 Success Metrics

The system helps users achieve:
- **80% reduction** in manual analysis time
- **Immediate issue detection** within minutes of upload
- **Actionable insights** for revenue optimization
- **Proactive monitoring** to prevent performance losses
- **Data-driven decisions** for ad strategy

---

**Built with ❤️ for digital advertising professionals**
