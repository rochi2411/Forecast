#!/bin/bash

# Renewable Energy Dashboard Startup Script
echo "🌱 Starting India Renewable Energy Forecasting Dashboard..."
echo "Please wait while we set up everything..."

# Check if we're in the right directory
if [ ! -f "dashboard.py" ]; then
    echo "Error: dashboard.py not found. Please run this script from the project directory."
    exit 1
fi

# Check if Python 3 is available
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed or not in PATH"
    exit 1
fi

# Check if pip is available
if ! command -v pip &> /dev/null && ! command -v pip3 &> /dev/null; then
    echo "Error: pip is not installed or not in PATH"
    exit 1
fi

# Install requirements if needed
if [ -f "requirements.txt" ]; then
    echo "Installing/updating requirements..."
    pip install -r requirements.txt --quiet
fi

# Run the dashboard launcher
echo "Launching dashboard..."
python3 run_dashboard.py

echo "Dashboard stopped. Thank you for using the Renewable Energy Forecasting Dashboard!"
