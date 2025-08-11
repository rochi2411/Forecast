from prophet.serialize import model_from_json
import pandas as pd

# Function to load a saved Prophet model
def load_model(json_path):
    with open(json_path, 'r') as fin:
        return model_from_json(fin.read())

# Load all three models
solar_model = load_model('serialized_solar_model.json')
wind_model  = load_model('serialized_wind_model.json')
res_model   = load_model('serialized_res_model.json')

# Forecast horizon (e.g., next 60 days)
forecast_horizon = 60

# Create a future dataframe based on the model's training range
future_solar = solar_model.make_future_dataframe(periods=forecast_horizon, freq='D')
future_wind  = wind_model.make_future_dataframe(periods=forecast_horizon, freq='D')
future_res   = res_model.make_future_dataframe(periods=forecast_horizon, freq='D')

# Predict for each model
solar_forecast = solar_model.predict(future_solar)
wind_forecast  = wind_model.predict(future_wind)
res_forecast   = res_model.predict(future_res)

# Combine results into one DataFrame
combined_forecast = pd.DataFrame({
    'ds': solar_forecast['ds'],  # common dates
    'solar_yhat': solar_forecast['yhat'],
    'wind_yhat': wind_forecast['yhat'],
    'res_yhat': res_forecast['yhat']
})

print(combined_forecast.tail())

# Optional: Save combined results
combined_forecast.to_csv('combined_forecast.csv', index=False)
