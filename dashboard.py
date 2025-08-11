import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import requests
from io import StringIO
from prophet import Prophet
from prophet.serialize import model_from_json
import json
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

# Page configuration
st.set_page_config(
    page_title="India Renewable Energy Forecasting Dashboard",
    page_icon="🌱",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #2E8B57;
        text-align: center;
        margin-bottom: 2rem;
        font-weight: bold;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #2E8B57;
    }
    .sidebar .sidebar-content {
        background-color: #f8f9fa;
    }
    .stSelectbox > div > div > select {
        background-color: white;
    }
</style>
""", unsafe_allow_html=True)

class RenewableEnergyDashboard:
    def __init__(self):
        self.data_url = "https://ckandev.indiadataportal.com/dataset/6b0ff86f-1a92-40a6-93fa-086be0334c8e/resource/f009766a-c8b1-4322-91dd-f13dd653b45b/download/daily-renewable-energy-generation.csv"
        self.data = self.load_data()
        self.load_models()
    
    @st.cache_data
    def load_data(_self):
        """Load and preprocess the renewable energy data"""
        try:
            response = requests.get(_self.data_url)
            if response.status_code == 200:
                df = pd.read_csv(StringIO(response.text))
                
                # Data preprocessing
                df.drop(columns=['id','state_code','total_renewable_energy'], inplace=True, errors='ignore')
                df_india = df[df['state_name']=='All India'].copy()
                df_india = df_india.drop(columns=['region','state_name'], errors='ignore').reset_index(drop=True)
                df_india['date'] = pd.to_datetime(df_india['date'])
                
                return df_india
            else:
                st.error(f"Failed to fetch data. Status code: {response.status_code}")
                return None
        except Exception as e:
            st.error(f"Error loading data: {str(e)}")
            return None
    
    def load_models(self):
        """Load pre-trained Prophet models"""
        self.models = {}
        model_files = {
            'wind': 'serialized_wind_model.json',
            'solar': 'serialized_solar_model.json',
            'other': 'serialized_res_model.json'
        }
        
        for energy_type, filename in model_files.items():
            try:
                with open(filename, 'r') as f:
                    self.models[energy_type] = model_from_json(f.read())
            except FileNotFoundError:
                st.warning(f"Model file {filename} not found. Forecasting for {energy_type} energy will be unavailable.")
                self.models[energy_type] = None
    
    def generate_forecast(self, energy_type, periods=60):
        """Generate forecast for specified energy type"""
        if self.models.get(energy_type) is None:
            return None
        
        model = self.models[energy_type]
        future = model.make_future_dataframe(periods=periods, freq='D')
        forecast = model.predict(future)
        
        return forecast
    
    def create_historical_trend_chart(self):
        """Create historical trend visualization"""
        if self.data is None:
            return None
        
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Wind Energy Generation', 'Solar Energy Generation', 
                          'Other Renewable Energy', 'Total Renewable Energy Trend'),
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"secondary_y": False}]]
        )
        
        # Wind Energy
        fig.add_trace(
            go.Scatter(x=self.data['date'], y=self.data['wind_energy'],
                      name='Wind Energy', line=dict(color='#1f77b4')),
            row=1, col=1
        )
        
        # Solar Energy
        fig.add_trace(
            go.Scatter(x=self.data['date'], y=self.data['solar_energy'],
                      name='Solar Energy', line=dict(color='#ff7f0e')),
            row=1, col=2
        )
        
        # Other Renewable Energy
        fig.add_trace(
            go.Scatter(x=self.data['date'], y=self.data['other_renewable_energy'],
                      name='Other Renewable', line=dict(color='#2ca02c')),
            row=2, col=1
        )
        
        # Total Renewable Energy
        total_renewable = (self.data['wind_energy'] + 
                          self.data['solar_energy'] + 
                          self.data['other_renewable_energy'])
        fig.add_trace(
            go.Scatter(x=self.data['date'], y=total_renewable,
                      name='Total Renewable', line=dict(color='#d62728')),
            row=2, col=2
        )
        
        fig.update_layout(
            height=600,
            title_text="Historical Renewable Energy Generation Trends in India",
            showlegend=False
        )
        
        return fig
    
    def create_forecast_chart(self, energy_type, periods):
        """Create forecast visualization"""
        forecast = self.generate_forecast(energy_type, periods)
        if forecast is None:
            return None
        
        # Map energy types to correct column names
        column_map = {
            'wind': 'wind_energy',
            'solar': 'solar_energy',
            'other': 'other_renewable_energy'
        }
        
        # Get historical data for the specific energy type
        column_name = column_map.get(energy_type, f'{energy_type}_energy')
        historical_data = self.data[['date', column_name]].copy()
        historical_data.columns = ['ds', 'y']
        
        fig = go.Figure()
        
        # Historical data
        fig.add_trace(go.Scatter(
            x=historical_data['ds'],
            y=historical_data['y'],
            mode='lines',
            name='Historical Data',
            line=dict(color='blue')
        ))
        
        # Forecast
        forecast_start = len(historical_data)
        fig.add_trace(go.Scatter(
            x=forecast['ds'][forecast_start:],
            y=forecast['yhat'][forecast_start:],
            mode='lines',
            name='Forecast',
            line=dict(color='red', dash='dash')
        ))
        
        # Confidence intervals
        fig.add_trace(go.Scatter(
            x=forecast['ds'][forecast_start:],
            y=forecast['yhat_upper'][forecast_start:],
            fill=None,
            mode='lines',
            line_color='rgba(0,0,0,0)',
            showlegend=False
        ))
        
        fig.add_trace(go.Scatter(
            x=forecast['ds'][forecast_start:],
            y=forecast['yhat_lower'][forecast_start:],
            fill='tonexty',
            mode='lines',
            line_color='rgba(0,0,0,0)',
            name='Confidence Interval',
            fillcolor='rgba(255,0,0,0.2)'
        ))
        
        fig.update_layout(
            title=f'{energy_type.title()} Energy Generation Forecast',
            xaxis_title='Date',
            yaxis_title='Energy Generation (MU)',
            hovermode='x unified'
        )
        
        return fig
    
    def create_seasonal_analysis(self):
        """Create seasonal analysis charts"""
        if self.data is None:
            return None
        
        # Add time features
        df_analysis = self.data.copy()
        df_analysis['month'] = df_analysis['date'].dt.month
        df_analysis['year'] = df_analysis['date'].dt.year
        df_analysis['day_of_week'] = df_analysis['date'].dt.day_name()
        
        # Monthly aggregation
        monthly_data = df_analysis.groupby('month').agg({
            'wind_energy': 'mean',
            'solar_energy': 'mean',
            'other_renewable_energy': 'mean'
        }).reset_index()
        
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Monthly Average Generation', 'Yearly Trend', 
                          'Day of Week Pattern', 'Energy Mix Distribution'),
            specs=[[{"secondary_y": False}, {"secondary_y": False}],
                   [{"secondary_y": False}, {"type": "pie"}]]
        )
        
        # Monthly patterns
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
                 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
        
        fig.add_trace(go.Bar(x=months, y=monthly_data['wind_energy'], 
                            name='Wind', marker_color='lightblue'), row=1, col=1)
        fig.add_trace(go.Bar(x=months, y=monthly_data['solar_energy'], 
                            name='Solar', marker_color='orange'), row=1, col=1)
        fig.add_trace(go.Bar(x=months, y=monthly_data['other_renewable_energy'], 
                            name='Other', marker_color='green'), row=1, col=1)
        
        # Yearly trend
        yearly_data = df_analysis.groupby('year').agg({
            'wind_energy': 'sum',
            'solar_energy': 'sum',
            'other_renewable_energy': 'sum'
        }).reset_index()
        
        fig.add_trace(go.Scatter(x=yearly_data['year'], y=yearly_data['wind_energy'],
                                name='Wind', line=dict(color='blue')), row=1, col=2)
        fig.add_trace(go.Scatter(x=yearly_data['year'], y=yearly_data['solar_energy'],
                                name='Solar', line=dict(color='orange')), row=1, col=2)
        fig.add_trace(go.Scatter(x=yearly_data['year'], y=yearly_data['other_renewable_energy'],
                                name='Other', line=dict(color='green')), row=1, col=2)
        
        # Day of week pattern
        dow_data = df_analysis.groupby('day_of_week').agg({
            'wind_energy': 'mean',
            'solar_energy': 'mean',
            'other_renewable_energy': 'mean'
        }).reset_index()
        
        dow_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        dow_data['day_of_week'] = pd.Categorical(dow_data['day_of_week'], categories=dow_order, ordered=True)
        dow_data = dow_data.sort_values('day_of_week')
        
        total_dow = dow_data['wind_energy'] + dow_data['solar_energy'] + dow_data['other_renewable_energy']
        fig.add_trace(go.Scatter(x=dow_data['day_of_week'], y=total_dow,
                                mode='lines+markers', name='Total Generation'), row=2, col=1)
        
        # Energy mix pie chart
        total_wind = df_analysis['wind_energy'].sum()
        total_solar = df_analysis['solar_energy'].sum()
        total_other = df_analysis['other_renewable_energy'].sum()
        
        fig.add_trace(go.Pie(labels=['Wind', 'Solar', 'Other'],
                            values=[total_wind, total_solar, total_other],
                            name="Energy Mix"), row=2, col=2)
        
        fig.update_layout(height=800, showlegend=False)
        return fig
    
    def create_comparison_chart(self):
        """Create energy source comparison chart"""
        if self.data is None:
            return None
        
        # Calculate statistics
        stats = {
            'Wind Energy': {
                'mean': self.data['wind_energy'].mean(),
                'max': self.data['wind_energy'].max(),
                'min': self.data['wind_energy'].min(),
                'std': self.data['wind_energy'].std()
            },
            'Solar Energy': {
                'mean': self.data['solar_energy'].mean(),
                'max': self.data['solar_energy'].max(),
                'min': self.data['solar_energy'].min(),
                'std': self.data['solar_energy'].std()
            },
            'Other Renewable': {
                'mean': self.data['other_renewable_energy'].mean(),
                'max': self.data['other_renewable_energy'].max(),
                'min': self.data['other_renewable_energy'].min(),
                'std': self.data['other_renewable_energy'].std()
            }
        }
        
        # Create comparison chart
        metrics = ['mean', 'max', 'min', 'std']
        energy_types = list(stats.keys())
        
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=('Average Generation', 'Maximum Generation', 
                          'Minimum Generation', 'Standard Deviation'),
        )
        
        colors = ['#1f77b4', '#ff7f0e', '#2ca02c']
        
        for i, metric in enumerate(metrics):
            row = (i // 2) + 1
            col = (i % 2) + 1
            
            values = [stats[energy_type][metric] for energy_type in energy_types]
            
            fig.add_trace(go.Bar(
                x=energy_types,
                y=values,
                name=metric.title(),
                marker_color=colors,
                showlegend=False
            ), row=row, col=col)
        
        fig.update_layout(height=600, title_text="Energy Source Comparison Statistics")
        return fig

def main():
    # Initialize dashboard
    dashboard = RenewableEnergyDashboard()
    
    # Header
    st.markdown('<h1 class="main-header">🌱 India Renewable Energy Forecasting Dashboard</h1>', 
                unsafe_allow_html=True)
    
    # Sidebar
    st.sidebar.title("Dashboard Controls")
    
    # Navigation
    page = st.sidebar.selectbox(
        "Select Page",
        ["Overview", "Historical Analysis", "Forecasting", "Seasonal Patterns"]
    )
    
    if page == "Overview":
        st.header("📊 Overview")
        
        if dashboard.data is not None:
            # Key metrics
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                total_wind = dashboard.data['wind_energy'].sum()
                st.metric("Total Wind Energy", f"{total_wind:,.0f} MU")
            
            with col2:
                total_solar = dashboard.data['solar_energy'].sum()
                st.metric("Total Solar Energy", f"{total_solar:,.0f} MU")
            
            with col3:
                total_other = dashboard.data['other_renewable_energy'].sum()
                st.metric("Total Other Renewable", f"{total_other:,.0f} MU")
            
            with col4:
                total_renewable = total_wind + total_solar + total_other
                st.metric("Total Renewable Energy", f"{total_renewable:,.0f} MU")
            
            # Historical trends
            st.subheader("Historical Trends")
            historical_chart = dashboard.create_historical_trend_chart()
            if historical_chart:
                st.plotly_chart(historical_chart, use_container_width=True)
            
            # Data summary
            st.subheader("Data Summary")
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**Dataset Information:**")
                st.write(f"- Data points: {len(dashboard.data):,}")
                st.write(f"- Date range: {dashboard.data['date'].min().strftime('%Y-%m-%d')} to {dashboard.data['date'].max().strftime('%Y-%m-%d')}")
                st.write(f"- Data source: India Open Data Portal")
            
            with col2:
                st.write("**Energy Sources:**")
                st.write("- Wind Energy")
                st.write("- Solar Energy") 
                st.write("- Other Renewable Energy (Hydro, Biomass, etc.)")
        else:
            st.error("Unable to load data. Please check your internet connection.")
    
    elif page == "Historical Analysis":
        st.header("📈 Historical Analysis")
        
        if dashboard.data is not None:
            # Energy source comparison
            st.subheader("Energy Source Comparison")
            comparison_chart = dashboard.create_comparison_chart()
            if comparison_chart:
                st.plotly_chart(comparison_chart, use_container_width=True)
            
            # Detailed data table
            st.subheader("Recent Data")
            st.dataframe(dashboard.data.tail(30), use_container_width=True)
            
            # Download data
            csv = dashboard.data.to_csv(index=False)
            st.download_button(
                label="Download Historical Data as CSV",
                data=csv,
                file_name=f"renewable_energy_data_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv"
            )
    
    elif page == "Forecasting":
        st.header("🔮 Energy Generation Forecasting")
        
        # Forecast controls
        col1, col2 = st.columns(2)
        
        with col1:
            energy_type = st.selectbox(
                "Select Energy Type",
                ["wind", "solar", "other"],
                format_func=lambda x: x.title() + " Energy"
            )
        
        with col2:
            forecast_days = st.slider("Forecast Period (days)", 7, 3650, 60)
        
        # Generate and display forecast
        if st.button("Generate Forecast"):
            with st.spinner("Generating forecast..."):
                forecast_chart = dashboard.create_forecast_chart(energy_type, forecast_days)
                
                if forecast_chart:
                    st.plotly_chart(forecast_chart, use_container_width=True)
                    
                    # Forecast summary
                    forecast_data = dashboard.generate_forecast(energy_type, forecast_days)
                    if forecast_data is not None:
                        future_data = forecast_data.tail(forecast_days)
                        
                        col1, col2, col3 = st.columns(3)
                        with col1:
                            st.metric("Average Forecast", f"{future_data['yhat'].mean():.1f} MU")
                        with col2:
                            st.metric("Maximum Forecast", f"{future_data['yhat'].max():.1f} MU")
                        with col3:
                            st.metric("Minimum Forecast", f"{future_data['yhat'].min():.1f} MU")
                        
                        # Download forecast
                        forecast_csv = future_data[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].to_csv(index=False)
                        st.download_button(
                            label="Download Forecast Data",
                            data=forecast_csv,
                            file_name=f"{energy_type}_energy_forecast_{datetime.now().strftime('%Y%m%d')}.csv",
                            mime="text/csv"
                        )
                else:
                    st.error(f"Unable to generate forecast for {energy_type} energy. Model may not be available.")
    
    elif page == "Seasonal Patterns":
        st.header("🌍 Seasonal Patterns & Analysis")
        
        if dashboard.data is not None:
            seasonal_chart = dashboard.create_seasonal_analysis()
            if seasonal_chart:
                st.plotly_chart(seasonal_chart, use_container_width=True)
            
            # Insights
            st.subheader("Key Seasonal Insights")
            
            # Calculate seasonal insights
            df_analysis = dashboard.data.copy()
            df_analysis['month'] = df_analysis['date'].dt.month
            
            monthly_avg = df_analysis.groupby('month').agg({
                'wind_energy': 'mean',
                'solar_energy': 'mean',
                'other_renewable_energy': 'mean'
            })
            
            # Find peak months
            wind_peak = monthly_avg['wind_energy'].idxmax()
            solar_peak = monthly_avg['solar_energy'].idxmax()
            other_peak = monthly_avg['other_renewable_energy'].idxmax()
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.info(f"**Wind Energy Peak:** Month {wind_peak}")
            with col2:
                st.info(f"**Solar Energy Peak:** Month {solar_peak}")
            with col3:
                st.info(f"**Other Renewable Peak:** Month {other_peak}")
            
            # Add key insights section
            st.subheader("📊 Key Insights")
            
            # Calculate growth trends
            df = dashboard.data.copy()
            df['year'] = df['date'].dt.year
            yearly_totals = df.groupby('year').agg({
                'wind_energy': 'sum',
                'solar_energy': 'sum',
                'other_renewable_energy': 'sum'
            })
            
            # Calculate growth rates if we have multiple years
            if len(yearly_totals) > 1:
                wind_growth = ((yearly_totals['wind_energy'].iloc[-1] - yearly_totals['wind_energy'].iloc[0]) / 
                              yearly_totals['wind_energy'].iloc[0] * 100)
                solar_growth = ((yearly_totals['solar_energy'].iloc[-1] - yearly_totals['solar_energy'].iloc[0]) / 
                               yearly_totals['solar_energy'].iloc[0] * 100)
                other_growth = ((yearly_totals['other_renewable_energy'].iloc[-1] - yearly_totals['other_renewable_energy'].iloc[0]) / 
                               yearly_totals['other_renewable_energy'].iloc[0] * 100)
            else:
                wind_growth = solar_growth = other_growth = 0
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown("### 🌪️ Wind Energy")
                st.write(f"- Average daily: {df['wind_energy'].mean():.1f} MU")
                st.write(f"- Growth rate: {wind_growth:.1f}%")
                st.write(f"- Peak month: {wind_peak}")
                st.write(f"- Volatility: {df['wind_energy'].std():.1f} MU")
            
            with col2:
                st.markdown("### ☀️ Solar Energy")
                st.write(f"- Average daily: {df['solar_energy'].mean():.1f} MU")
                st.write(f"- Growth rate: {solar_growth:.1f}%")
                st.write(f"- Peak month: {solar_peak}")
                st.write(f"- Volatility: {df['solar_energy'].std():.1f} MU")
            
            with col3:
                st.markdown("### 🔋 Other Renewable")
                st.write(f"- Average daily: {df['other_renewable_energy'].mean():.1f} MU")
                st.write(f"- Growth rate: {other_growth:.1f}%")
                st.write(f"- Peak month: {other_peak}")
                st.write(f"- Volatility: {df['other_renewable_energy'].std():.1f} MU")
    
if __name__ == "__main__":
    main()
