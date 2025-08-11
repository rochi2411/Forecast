import pandas as pd
import numpy as np
from prophet import Prophet
from prophet.serialize import model_from_json, model_to_json
import requests
from io import StringIO
import itertools
from sklearn.metrics import mean_absolute_error, mean_squared_error
import warnings
warnings.filterwarnings('ignore')

class AdvancedRenewableEnergyForecaster:
    """
    Advanced forecasting class with enhanced features for renewable energy prediction
    """
    
    def __init__(self):
        self.data_url = "https://ckandev.indiadataportal.com/dataset/6b0ff86f-1a92-40a6-93fa-086be0334c8e/resource/f009766a-c8b1-4322-91dd-f13dd653b45b/download/daily-renewable-energy-generation.csv"
        self.models = {}
        self.data = None
        self.forecasts = {}
        
    def load_data(self):
        """Load and preprocess renewable energy data"""
        try:
            response = requests.get(self.data_url)
            if response.status_code == 200:
                df = pd.read_csv(StringIO(response.text))
                
                # Data preprocessing
                df.drop(columns=['id','state_code','total_renewable_energy'], inplace=True, errors='ignore')
                df_india = df[df['state_name']=='All India'].copy()
                df_india = df_india.drop(columns=['region','state_name'], errors='ignore').reset_index(drop=True)
                df_india['date'] = pd.to_datetime(df_india['date'])
                
                # Sort by date
                df_india = df_india.sort_values('date').reset_index(drop=True)
                
                self.data = df_india
                print(f"Data loaded successfully: {len(df_india)} records from {df_india['date'].min()} to {df_india['date'].max()}")
                return True
            else:
                print(f"Failed to fetch data. Status code: {response.status_code}")
                return False
        except Exception as e:
            print(f"Error loading data: {str(e)}")
            return False
    
    def prepare_prophet_data(self, energy_type):
        """Prepare data in Prophet format"""
        if self.data is None:
            print("No data available. Please load data first.")
            return None
        
        column_map = {
            'wind': 'wind_energy',
            'solar': 'solar_energy', 
            'other': 'other_renewable_energy'
        }
        
        if energy_type not in column_map:
            print(f"Invalid energy type: {energy_type}")
            return None
        
        prophet_data = self.data[['date', column_map[energy_type]]].copy()
        prophet_data.columns = ['ds', 'y']
        
        # Remove any missing values
        prophet_data = prophet_data.dropna()
        
        return prophet_data
    
    def hyperparameter_tuning(self, energy_type, test_size=30):
        """Perform hyperparameter tuning for Prophet model"""
        prophet_data = self.prepare_prophet_data(energy_type)
        if prophet_data is None:
            return None
        
        # Split data
        train_data = prophet_data.iloc[:-test_size]
        test_data = prophet_data.iloc[-test_size:]
        
        # Parameter grid
        param_grid = {
            'changepoint_prior_scale': [0.001, 0.01, 0.05, 0.1, 0.5],
            'seasonality_prior_scale': [0.01, 0.1, 0.5, 1.0, 10.0],
            'holidays_prior_scale': [0.01, 0.1, 1.0, 10.0],
            'seasonality_mode': ['additive', 'multiplicative']
        }
        
        # Generate all combinations
        all_params = [dict(zip(param_grid.keys(), v)) for v in itertools.product(*param_grid.values())]
        
        best_params = None
        best_rmse = float('inf')
        
        print(f"Testing {len(all_params)} parameter combinations for {energy_type} energy...")
        
        for i, params in enumerate(all_params):
            try:
                # Set interval width based on energy type
                interval_width = 0.95 if energy_type == 'other' else 0.8
                
                model = Prophet(
                    changepoint_prior_scale=params['changepoint_prior_scale'],
                    seasonality_prior_scale=params['seasonality_prior_scale'],
                    holidays_prior_scale=params['holidays_prior_scale'],
                    seasonality_mode=params['seasonality_mode'],
                    interval_width=interval_width,
                    daily_seasonality=False,
                    weekly_seasonality=True,
                    yearly_seasonality=True
                )
                
                model.fit(train_data)
                
                # Make predictions
                future = model.make_future_dataframe(periods=test_size, freq='D')
                forecast = model.predict(future)
                
                # Calculate RMSE on test set
                y_true = test_data['y'].values
                y_pred = forecast.tail(test_size)['yhat'].values
                
                rmse = np.sqrt(mean_squared_error(y_true, y_pred))
                
                if rmse < best_rmse:
                    best_rmse = rmse
                    best_params = params.copy()
                    best_params['interval_width'] = interval_width
                
                if (i + 1) % 20 == 0:
                    print(f"Completed {i + 1}/{len(all_params)} combinations. Best RMSE so far: {best_rmse:.2f}")
                    
            except Exception as e:
                continue
        
        print(f"Best parameters for {energy_type}: {best_params}")
        print(f"Best RMSE: {best_rmse:.2f}")
        
        return best_params
    
    def train_model(self, energy_type, params=None):
        """Train Prophet model with given or optimized parameters"""
        prophet_data = self.prepare_prophet_data(energy_type)
        if prophet_data is None:
            return None
        
        # Use provided parameters or default ones
        if params is None:
            params = {
                'changepoint_prior_scale': 0.05,
                'seasonality_prior_scale': 0.1,
                'holidays_prior_scale': 0.1,
                'seasonality_mode': 'additive',
                'interval_width': 0.95 if energy_type == 'other' else 0.8
            }
        
        # Create and train model
        model = Prophet(
            changepoint_prior_scale=params['changepoint_prior_scale'],
            seasonality_prior_scale=params['seasonality_prior_scale'],
            holidays_prior_scale=params['holidays_prior_scale'],
            seasonality_mode=params['seasonality_mode'],
            interval_width=params['interval_width'],
            daily_seasonality=False,
            weekly_seasonality=True,
            yearly_seasonality=True
        )
        
        model.fit(prophet_data)
        
        # Store model
        self.models[energy_type] = model
        
        print(f"Model trained successfully for {energy_type} energy")
        return model
    
    def generate_forecast(self, energy_type, periods=60):
        """Generate forecast for specified periods"""
        if energy_type not in self.models:
            print(f"No trained model found for {energy_type}. Please train the model first.")
            return None
        
        model = self.models[energy_type]
        
        # Create future dataframe
        future = model.make_future_dataframe(periods=periods, freq='D')
        
        # Generate forecast
        forecast = model.predict(future)
        
        # Store forecast
        self.forecasts[energy_type] = forecast
        
        return forecast
    
    def evaluate_model(self, energy_type, test_size=30):
        """Evaluate model performance"""
        if energy_type not in self.models:
            print(f"No trained model found for {energy_type}")
            return None
        
        prophet_data = self.prepare_prophet_data(energy_type)
        if prophet_data is None:
            return None
        
        # Split data
        train_data = prophet_data.iloc[:-test_size]
        test_data = prophet_data.iloc[-test_size:]
        
        # Generate predictions
        model = self.models[energy_type]
        future = model.make_future_dataframe(periods=test_size, freq='D')
        forecast = model.predict(future)
        
        # Calculate metrics
        y_true = test_data['y'].values
        y_pred = forecast.tail(test_size)['yhat'].values
        
        metrics = {
            'MAE': mean_absolute_error(y_true, y_pred),
            'RMSE': np.sqrt(mean_squared_error(y_true, y_pred)),
            'MAPE': np.mean(np.abs((y_true - y_pred) / y_true)) * 100
        }
        
        print(f"Model evaluation for {energy_type} energy:")
        for metric, value in metrics.items():
            print(f"{metric}: {value:.2f}")
        
        return metrics
    
    def save_model(self, energy_type, filename=None):
        """Save trained model to JSON file"""
        if energy_type not in self.models:
            print(f"No trained model found for {energy_type}")
            return False
        
        if filename is None:
            filename = f'advanced_{energy_type}_model.json'
        
        try:
            with open(filename, 'w') as f:
                f.write(model_to_json(self.models[energy_type]))
            print(f"Model saved to {filename}")
            return True
        except Exception as e:
            print(f"Error saving model: {str(e)}")
            return False
    
    def load_model(self, energy_type, filename=None):
        """Load trained model from JSON file"""
        if filename is None:
            filename = f'advanced_{energy_type}_model.json'
        
        try:
            with open(filename, 'r') as f:
                self.models[energy_type] = model_from_json(f.read())
            print(f"Model loaded from {filename}")
            return True
        except Exception as e:
            print(f"Error loading model: {str(e)}")
            return False
    
    def get_forecast_summary(self, energy_type, periods=60):
        """Get summary statistics for forecast"""
        if energy_type not in self.forecasts:
            forecast = self.generate_forecast(energy_type, periods)
            if forecast is None:
                return None
        else:
            forecast = self.forecasts[energy_type]
        
        # Get future predictions only
        future_forecast = forecast.tail(periods)
        
        summary = {
            'mean_forecast': future_forecast['yhat'].mean(),
            'max_forecast': future_forecast['yhat'].max(),
            'min_forecast': future_forecast['yhat'].min(),
            'std_forecast': future_forecast['yhat'].std(),
            'trend_direction': 'increasing' if future_forecast['yhat'].iloc[-1] > future_forecast['yhat'].iloc[0] else 'decreasing',
            'confidence_range': future_forecast['yhat_upper'].mean() - future_forecast['yhat_lower'].mean()
        }
        
        return summary
    
    def train_all_models(self, tune_hyperparameters=False):
        """Train models for all energy types"""
        energy_types = ['wind', 'solar', 'other']
        
        if self.data is None:
            print("Loading data...")
            if not self.load_data():
                return False
        
        for energy_type in energy_types:
            print(f"\nTraining model for {energy_type} energy...")
            
            if tune_hyperparameters:
                print("Performing hyperparameter tuning...")
                best_params = self.hyperparameter_tuning(energy_type)
                self.train_model(energy_type, best_params)
            else:
                self.train_model(energy_type)
            
            # Evaluate model
            self.evaluate_model(energy_type)
            
            # Save model
            self.save_model(energy_type)
        
        print("\nAll models trained successfully!")
        return True
    
    def generate_combined_forecast(self, periods=60):
        """Generate combined forecast for all energy types"""
        energy_types = ['wind', 'solar', 'other']
        combined_forecast = None
        
        for energy_type in energy_types:
            forecast = self.generate_forecast(energy_type, periods)
            if forecast is None:
                continue
            
            if combined_forecast is None:
                combined_forecast = forecast[['ds']].copy()
            
            # Add forecast columns
            combined_forecast[f'{energy_type}_forecast'] = forecast['yhat']
            combined_forecast[f'{energy_type}_lower'] = forecast['yhat_lower']
            combined_forecast[f'{energy_type}_upper'] = forecast['yhat_upper']
        
        if combined_forecast is not None:
            # Calculate total renewable energy forecast
            forecast_cols = [col for col in combined_forecast.columns if col.endswith('_forecast')]
            combined_forecast['total_renewable_forecast'] = combined_forecast[forecast_cols].sum(axis=1)
            
            # Save combined forecast
            filename = f'combined_renewable_forecast_{periods}days.csv'
            combined_forecast.to_csv(filename, index=False)
            print(f"Combined forecast saved to {filename}")
        
        return combined_forecast

def main():
    """Main function to demonstrate the advanced forecasting capabilities"""
    print("Advanced Renewable Energy Forecasting System")
    print("=" * 50)
    
    # Initialize forecaster
    forecaster = AdvancedRenewableEnergyForecaster()
    
    # Load data
    print("Loading data...")
    if not forecaster.load_data():
        print("Failed to load data. Exiting.")
        return
    
    # Train all models (with hyperparameter tuning - set to False for faster execution)
    print("\nTraining models...")
    forecaster.train_all_models(tune_hyperparameters=False)
    
    # Generate forecasts
    print("\nGenerating forecasts...")
    combined_forecast = forecaster.generate_combined_forecast(periods=90)
    
    # Print forecast summaries
    print("\nForecast Summaries:")
    print("-" * 30)
    
    for energy_type in ['wind', 'solar', 'other']:
        summary = forecaster.get_forecast_summary(energy_type, 90)
        if summary:
            print(f"\n{energy_type.title()} Energy (90-day forecast):")
            print(f"  Average: {summary['mean_forecast']:.1f} MU")
            print(f"  Range: {summary['min_forecast']:.1f} - {summary['max_forecast']:.1f} MU")
            print(f"  Trend: {summary['trend_direction']}")
            print(f"  Confidence Range: ±{summary['confidence_range']:.1f} MU")

if __name__ == "__main__":
    main()
