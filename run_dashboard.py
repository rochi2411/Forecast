#!/usr/bin/env python3
"""
Renewable Energy Forecasting Dashboard Launcher
This script sets up and runs the complete dashboard application
"""

import os
import sys
import subprocess
import time
import threading
from pathlib import Path

def check_requirements():
    """Check if all required packages are installed"""
    print("Checking requirements...")
    
    required_packages = [
        'streamlit', 'plotly', 'pandas', 'numpy', 
        'requests', 'prophet', 'sklearn'  # Changed from 'scikit-learn' to 'sklearn'
    ]
    
    missing_packages = []
    
    for package in required_packages:
        try:
            __import__(package)
        except ImportError:
            missing_packages.append(package)
    
    if missing_packages:
        print(f"Missing packages: {', '.join(missing_packages)}")
        print("Installing missing packages...")
        
        try:
            subprocess.check_call([
                sys.executable, '-m', 'pip', 'install', 
                '-r', 'requirements.txt'
            ])
            print("Packages installed successfully!")
        except subprocess.CalledProcessError:
            print("Failed to install packages. Please install manually:")
            print(f"pip install {' '.join(missing_packages)}")
            return False
    
    print("All requirements satisfied!")
    return True

def setup_models():
    """Set up and train models if they don't exist"""
    model_files = [
        'serialized_wind_model.json',
        'serialized_solar_model.json', 
        'serialized_res_model.json'
    ]
    
    missing_models = [f for f in model_files if not os.path.exists(f)]
    
    if missing_models:
        print(f"Missing model files: {', '.join(missing_models)}")
        print("Training models... This may take a few minutes.")
        
        try:
            # Run the original training pipeline
            if os.path.exists('Training_pipeline.py'):
                subprocess.run([sys.executable, 'Training_pipeline.py'], check=True)
                print("Models trained successfully!")
            else:
                print("Training pipeline not found. Using advanced forecasting...")
                subprocess.run([sys.executable, 'advanced_forecasting.py'], check=True)
                print("Advanced models trained successfully!")
        except subprocess.CalledProcessError as e:
            print(f"Failed to train models: {e}")
            print("Dashboard will run with limited functionality.")
    else:
        print("All model files found!")

def run_data_pipeline():
    """Run the data pipeline in background"""
    print("Starting data pipeline...")
    try:
        # Try simple pipeline first
        if os.path.exists('simple_data_pipeline.py'):
            subprocess.Popen([sys.executable, 'simple_data_pipeline.py'])
        elif os.path.exists('data_pipeline.py'):
            subprocess.Popen([sys.executable, 'data_pipeline.py'])
        print("Data pipeline started successfully!")
    except Exception as e:
        print(f"Failed to start data pipeline: {e}")
        print("Dashboard will continue without background data updates")

def launch_dashboard():
    """Launch the Streamlit dashboard"""
    print("Launching dashboard...")
    print("=" * 50)
    print("🌱 India Renewable Energy Forecasting Dashboard")
    print("=" * 50)
    print("Dashboard will open in your default web browser")
    print("URL: http://localhost:8501")
    print("Press Ctrl+C to stop the dashboard")
    print("=" * 50)
    
    try:
        subprocess.run([
            'streamlit', 'run', 'dashboard.py',
            '--server.port', '8501',
            '--server.address', 'localhost',
            '--browser.gatherUsageStats', 'false'
        ])
    except KeyboardInterrupt:
        print("\nDashboard stopped by user")
    except FileNotFoundError:
        print("Streamlit not found. Installing...")
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', 'streamlit'])
        print("Please run the script again.")
    except Exception as e:
        print(f"Failed to launch dashboard: {e}")

def create_startup_script():
    """Create a startup script for easy launching"""
    startup_script = """#!/bin/bash
# Renewable Energy Dashboard Startup Script

echo "Starting Renewable Energy Forecasting Dashboard..."
echo "Please wait while we set up everything..."

# Activate virtual environment if it exists
if [ -d "venv" ]; then
    source venv/bin/activate
    echo "Virtual environment activated"
fi

# Run the dashboard launcher
python3 run_dashboard.py

echo "Dashboard stopped"
"""
    
    with open('start_dashboard.sh', 'w') as f:
        f.write(startup_script)
    
    # Make it executable
    os.chmod('start_dashboard.sh', 0o755)
    print("Startup script created: start_dashboard.sh")

def show_help():
    """Show help information"""
    help_text = """
Renewable Energy Forecasting Dashboard
=====================================

This dashboard provides comprehensive analysis and forecasting of renewable energy generation in India.

Features:
- Interactive visualizations of historical renewable energy data
- Advanced forecasting using Prophet models
- Seasonal pattern analysis
- Data quality monitoring
- Export capabilities

Files in this project:
- dashboard.py: Main Streamlit dashboard application
- advanced_forecasting.py: Enhanced forecasting models
- data_pipeline.py: Data management and quality monitoring
- Training_pipeline.py: Original model training script
- requirements.txt: Python package dependencies

Usage:
1. Run this script: python run_dashboard.py
2. Or use the startup script: ./start_dashboard.sh
3. Open http://localhost:8501 in your browser

Commands:
- python run_dashboard.py --help: Show this help
- python run_dashboard.py --setup-only: Only setup models, don't run dashboard
- python run_dashboard.py --no-models: Skip model setup
- python run_dashboard.py --port PORT: Use custom port (default: 8501)

For support or issues, check the logs or contact the development team.
"""
    print(help_text)

def main():
    """Main function"""
    import argparse
    
    parser = argparse.ArgumentParser(description='Renewable Energy Dashboard Launcher')
    parser.add_argument('--help-detailed', action='store_true', help='Show detailed help')
    parser.add_argument('--setup-only', action='store_true', help='Only setup models, don\'t run dashboard')
    parser.add_argument('--no-models', action='store_true', help='Skip model setup')
    parser.add_argument('--port', type=int, default=8501, help='Port for dashboard (default: 8501)')
    parser.add_argument('--create-startup', action='store_true', help='Create startup script')
    
    args = parser.parse_args()
    
    if args.help_detailed:
        show_help()
        return
    
    if args.create_startup:
        create_startup_script()
        return
    
    print("🌱 Renewable Energy Forecasting Dashboard Setup")
    print("=" * 55)
    
    # Step 1: Check requirements
    if not check_requirements():
        print("Please install required packages and try again.")
        return
    
    # Step 2: Setup models (unless skipped)
    if not args.no_models:
        setup_models()
    
    # Step 3: Setup data pipeline
    if os.path.exists('data_pipeline.py'):
        # Run data pipeline in background thread
        pipeline_thread = threading.Thread(target=run_data_pipeline)
        pipeline_thread.daemon = True
        pipeline_thread.start()
        time.sleep(2)  # Give it time to start
    
    if args.setup_only:
        print("Setup completed!")
        return
    
    # Step 4: Launch dashboard
    launch_dashboard()

if __name__ == "__main__":
    main()
