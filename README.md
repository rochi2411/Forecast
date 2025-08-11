# 🌱 India Renewable Energy Forecasting Dashboard

An end-to-end interactive dashboard for analyzing and forecasting renewable energy generation in India. This comprehensive solution provides real-time insights, advanced forecasting capabilities, and data-driven recommendations for renewable energy planning.

## 🚀 Features

### 📊 Interactive Dashboard
- **Real-time Data Visualization**: Interactive charts and graphs using Plotly
- **Multi-page Navigation**: Organized sections for different types of analysis
- **Responsive Design**: Works on desktop and mobile devices
- **Export Capabilities**: Download data and forecasts in multiple formats

### 🔮 Advanced Forecasting
- **Prophet-based Models**: Facebook's Prophet for time series forecasting
- **Hyperparameter Tuning**: Automated optimization for best model performance
- **Multiple Energy Sources**: Separate models for wind, solar, and other renewable energy
- **Confidence Intervals**: Uncertainty quantification in forecasts
- **Seasonal Analysis**: Detailed seasonal pattern recognition

### 📈 Comprehensive Analysis
- **Historical Trends**: Multi-year trend analysis
- **Seasonal Patterns**: Monthly, weekly, and daily pattern analysis
- **Energy Mix Analysis**: Comparative analysis of different renewable sources
- **Performance Metrics**: Model evaluation and accuracy metrics
- **Data Quality Monitoring**: Automated data validation and quality scoring

### 🔄 Data Pipeline
- **Automated Data Updates**: Scheduled data fetching and processing
- **Data Quality Checks**: Comprehensive validation and cleaning
- **Database Management**: SQLite database for efficient data storage
- **Export Functions**: Multiple format support (CSV, Excel, JSON)

## 📁 Project Structure

```
Forecast/
├── dashboard.py                    # Main Streamlit dashboard application
├── advanced_forecasting.py        # Enhanced forecasting models with tuning
├── data_pipeline.py               # Data management and quality monitoring
├── Training_pipeline.py           # Original model training script
├── Forecasting.py                 # Basic forecasting script
├── EDA_forecast.ipynb             # Exploratory data analysis notebook
├── run_dashboard.py               # Dashboard launcher and setup script
├── requirements.txt               # Python dependencies
├── README.md                      # This file
├── serialized_wind_model.json     # Trained wind energy model
├── serialized_solar_model.json    # Trained solar energy model
├── serialized_res_model.json      # Trained other renewable energy model
└── renewable_energy.db            # SQLite database (created automatically)
```

## 🛠️ Installation & Setup

### Prerequisites
- Python 3.8 or higher
- Internet connection (for data fetching)
- 4GB+ RAM recommended

### Quick Start

1. **Clone or download the project**
   ```bash
   cd /path/to/project/Forecast
   ```

2. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Launch the dashboard**
   ```bash
   python run_dashboard.py
   ```

4. **Access the dashboard**
   - Open your browser and go to `http://localhost:8501`
   - The dashboard will automatically set up models and data on first run

### Alternative Setup Methods

#### Using the startup script (Linux/Mac)
```bash
chmod +x start_dashboard.sh
./start_dashboard.sh
```

#### Manual setup
```bash
# Install dependencies
pip install streamlit plotly pandas numpy requests prophet scikit-learn

# Train models (optional - will be done automatically)
python Training_pipeline.py

# Run dashboard
streamlit run dashboard.py
```

## 📊 Dashboard Pages

### 1. Overview
- Key performance metrics
- Historical trend visualization
- Data summary and statistics
- Quick insights into renewable energy generation

### 2. Historical Analysis
- Detailed historical data exploration
- Energy source comparison charts
- Statistical analysis and trends
- Data export functionality

### 3. Forecasting
- Interactive forecasting interface
- Customizable forecast periods (7+ days, no upper limit)
- Confidence interval visualization
- Forecast accuracy metrics
- Downloadable forecast results

### 4. Seasonal Patterns
- Monthly and yearly trend analysis
- Day-of-week patterns
- Energy mix distribution
- Seasonal insights and key performance metrics
- Growth trends and volatility analysis

## 🔧 Configuration Options

### Dashboard Customization
```python
# In dashboard.py, modify these settings:
st.set_page_config(
    page_title="Your Custom Title",
    page_icon="🌱",
    layout="wide"
)
```

### Forecasting Parameters
```python
# In advanced_forecasting.py, adjust hyperparameters:
param_grid = {
    'changepoint_prior_scale': [0.001, 0.01, 0.05, 0.1, 0.5],
    'seasonality_prior_scale': [0.01, 0.1, 0.5, 1.0, 10.0],
    # Add more parameters as needed
}
```

### Data Pipeline Settings
```python
# In data_pipeline.py, configure update frequency:
schedule.every(24).hours.do(pipeline.run_pipeline)  # Daily updates
```

## 📊 Data Sources

- **Primary Source**: India Open Data Portal
- **URL**: https://ckandev.indiadataportal.com/dataset/.../daily-renewable-energy-generation.csv
- **Coverage**: All India renewable energy generation data
- **Frequency**: Daily updates
- **Time Range**: 2019-2025 (as available)

### Data Fields
- `date`: Date of generation
- `wind_energy`: Wind energy generation (MU)
- `solar_energy`: Solar energy generation (MU)
- `other_renewable_energy`: Other renewable sources (MU)

## 🤖 Machine Learning Models

### Prophet Models
- **Wind Energy Model**: Optimized for wind generation patterns
- **Solar Energy Model**: Tuned for solar generation seasonality
- **Other Renewable Model**: Configured for hydro/biomass patterns

### Model Features
- Automatic seasonality detection
- Holiday effects handling
- Trend changepoint detection
- Uncertainty quantification
- Cross-validation for parameter tuning

### Performance Metrics
- **MAE**: Mean Absolute Error
- **RMSE**: Root Mean Square Error
- **MAPE**: Mean Absolute Percentage Error

## 🔄 Automated Features

### Data Pipeline
- **Scheduled Updates**: Automatic data fetching every 24 hours
- **Quality Monitoring**: Automated data validation and scoring
- **Error Handling**: Robust error handling and logging
- **Database Management**: Efficient data storage and retrieval

### Model Management
- **Auto-retraining**: Models retrain when new data is available
- **Performance Tracking**: Continuous model performance monitoring
- **Version Control**: Model versioning and rollback capabilities

## 📈 Usage Examples

### Basic Forecasting
```python
from advanced_forecasting import AdvancedRenewableEnergyForecaster

# Initialize forecaster
forecaster = AdvancedRenewableEnergyForecaster()

# Load data and train models
forecaster.load_data()
forecaster.train_all_models()

# Generate 30-day forecast
forecast = forecaster.generate_forecast('solar', periods=30)
```

### Data Pipeline Usage
```python
from data_pipeline import RenewableEnergyDataPipeline

# Initialize pipeline
pipeline = RenewableEnergyDataPipeline()

# Run complete pipeline
pipeline.run_pipeline()

# Get latest data
latest_data = pipeline.get_latest_data(days=30)
```

## 🚀 Deployment Options

### Local Development
```bash
python run_dashboard.py
```

### Production Deployment

#### Using Docker (Recommended)
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY . .

RUN pip install -r requirements.txt

EXPOSE 8501

CMD ["streamlit", "run", "dashboard.py", "--server.port=8501", "--server.address=0.0.0.0"]
```

#### Using Cloud Platforms
- **Streamlit Cloud**: Direct deployment from GitHub
- **AWS EC2**: Deploy on Amazon EC2 instances
- **Google Cloud Run**: Containerized deployment
- **Heroku**: Platform-as-a-Service deployment

### Environment Variables
```bash
export STREAMLIT_SERVER_PORT=8501
export STREAMLIT_SERVER_ADDRESS=0.0.0.0
export DATA_UPDATE_INTERVAL=24  # hours
```

## 🔍 Troubleshooting

### Common Issues

#### 1. Model files not found
```bash
# Solution: Run training pipeline
python Training_pipeline.py
# Or use advanced training
python advanced_forecasting.py
```

#### 2. Data fetching errors
```bash
# Check internet connection
# Verify API endpoint availability
# Check logs in data_pipeline.log
```

#### 3. Dashboard not loading
```bash
# Check if port 8501 is available
# Try different port: streamlit run dashboard.py --server.port 8502
# Check firewall settings
```

#### 4. Memory issues
```bash
# Reduce forecast periods
# Use smaller datasets for testing
# Increase system RAM or use cloud deployment
```

### Logs and Debugging
- Dashboard logs: Check terminal output
- Data pipeline logs: `data_pipeline.log`
- Model training logs: Check console output during training

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a virtual environment
3. Install development dependencies
4. Make your changes
5. Test thoroughly
6. Submit a pull request

### Code Style
- Follow PEP 8 guidelines
- Use meaningful variable names
- Add docstrings to functions
- Include error handling

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Data Source**: India Open Data Portal
- **Forecasting Library**: Facebook Prophet
- **Dashboard Framework**: Streamlit
- **Visualization**: Plotly
- **Data Processing**: Pandas, NumPy

## 📞 Support

For support, issues, or feature requests:
1. Check the troubleshooting section
2. Review existing issues in the repository
3. Create a new issue with detailed information
4. Contact the development team

## 🔮 Future Enhancements

- [ ] Real-time data streaming
- [ ] Advanced ML models (LSTM, ARIMA)
- [ ] Weather data integration
- [ ] Multi-region analysis
- [ ] API endpoints for external integration
- [ ] Mobile app development
- [ ] Advanced alerting system
- [ ] Integration with energy trading platforms

---

**Made with ❤️ for sustainable energy future in India** 🇮🇳

Last updated: August 2025
