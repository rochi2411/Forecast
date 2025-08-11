import itertools
import requests
from io import StringIO
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from prophet import Prophet
from sklearn.metrics import mean_squared_error
from prophet.serialize import model_to_json, model_from_json


url = "https://ckandev.indiadataportal.com/dataset/6b0ff86f-1a92-40a6-93fa-086be0334c8e/resource/f009766a-c8b1-4322-91dd-f13dd653b45b/download/daily-renewable-energy-generation.csv"

response = requests.get(url)
if response.status_code == 200:
    df = pd.read_csv(StringIO(response.text))
else:
    print("Failed to fetch data — status code:", response.status_code)

# Basic EDA

df.drop(columns=['id','state_code','total_renewable_energy'],inplace=True)
df_india=df[df['state_name']=='All India']
df_india=df_india.drop(columns=['region','state_name']).reset_index(drop=True)

# Convert 'date' column to datetime if it's not already
df_india['date'] = pd.to_datetime(df_india['date'])

wind_df = df_india.reset_index()[['date', 'wind_energy']].rename(columns={'date': 'ds', 'wind_energy': 'y'})
solar_df = df_india.reset_index()[['date', 'solar_energy']].rename(columns={'date': 'ds', 'solar_energy': 'y'})
res_df = df_india.reset_index()[['date', 'other_renewable_energy']].rename(columns={'date': 'ds', 'other_renewable_energy': 'y'})

# -----------------------
# Configurations
# -----------------------
datasets = {
    "wind": wind_df,       # replace with your cleaned Prophet-ready dataframe
    "solar": solar_df,     
    "res": res_df          
}

param_grid = {  
    'changepoint_prior_scale': [0.001, 0.01, 0.05, 0.1, 0.5],
    'seasonality_prior_scale': [0.01, 0.1, 0.5, 1.0, 10.0],
}

# periods for testing (forecast horizon)
forecast_horizon = 30  # last 30 days for testing

# -----------------------
# Function to run tuning + fit + plot
# -----------------------
def tune_and_forecast(df, name):
    print(f"\n==== {name.upper()} ====")

    if(name =='res'):
        interval_width=0.95  # show wide uncertainty intervals
    else:
        interval_width=0.8
    
    # Split train/test
    train_df = df.iloc[:-forecast_horizon]
    test_df = df.iloc[-forecast_horizon:]
    
    all_params = [dict(zip(param_grid.keys(), v)) for v in itertools.product(*param_grid.values())]
    rmses = []
    
    for params in all_params:
        model = Prophet(
            **params,
            interval_width=interval_width
        )
        model.fit(train_df)
        
        future = model.make_future_dataframe(periods=len(test_df), freq='D')
        forecast = model.predict(future)
        
        y_true = test_df['y'].values
        y_pred = forecast.tail(len(test_df))['yhat'].values
        
        rmse = np.sqrt(mean_squared_error(y_true, y_pred))
        rmses.append(rmse)
    
    tuning_results = pd.DataFrame(all_params)
    tuning_results['rmse'] = rmses
    best_params = tuning_results.loc[tuning_results['rmse'].idxmin()]
    
    print(f"Best params for {name.upper()}: {best_params.to_dict()}")
    
    # Fit best model
    best_model = Prophet(
        changepoint_prior_scale=best_params['changepoint_prior_scale'],
        seasonality_prior_scale=best_params['seasonality_prior_scale'],
        interval_width=interval_width
    )
    best_model.fit(train_df)
    
    future = best_model.make_future_dataframe(periods=len(test_df), freq='D')
    forecast = best_model.predict(future)
    
    # Plot
    fig = best_model.plot(forecast)
    plt.title(f"{name.upper()} Forecast")
    plt.legend(['Observed', 'Forecast', 'Confidence Interval'])
    plt.show()
    
    return forecast, best_params, best_model

# -----------------------
# Run for all datasets
# -----------------------
results = {}
for name, df in datasets.items():
    forecast, params, model = tune_and_forecast(df, name)

    with open(f'serialized_{name}_model.json', 'w') as fout:
        fout.write(model_to_json(model))  # Save model

    results[name] = {
        "forecast": forecast,
        "params": params
    }


