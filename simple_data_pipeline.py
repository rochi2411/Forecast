import pandas as pd
import numpy as np
import requests
from io import StringIO
import sqlite3
from datetime import datetime
import logging
import os

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)

class SimpleRenewableEnergyDataPipeline:
    """
    Simplified data pipeline for renewable energy data management
    """
    
    def __init__(self, db_path='renewable_energy.db'):
        self.data_url = "https://ckandev.indiadataportal.com/dataset/6b0ff86f-1a92-40a6-93fa-086be0334c8e/resource/f009766a-c8b1-4322-91dd-f13dd653b45b/download/daily-renewable-energy-generation.csv"
        self.db_path = db_path
        self.setup_database()
    
    def setup_database(self):
        """Initialize SQLite database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS renewable_energy_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date DATE UNIQUE,
                    wind_energy REAL,
                    solar_energy REAL,
                    other_renewable_energy REAL,
                    total_renewable_energy REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            conn.close()
            logging.info("Database setup completed successfully")
            
        except Exception as e:
            logging.error(f"Error setting up database: {str(e)}")
    
    def fetch_and_process_data(self):
        """Fetch and process data from API"""
        try:
            logging.info("Fetching data from API...")
            response = requests.get(self.data_url, timeout=30)
            
            if response.status_code == 200:
                df = pd.read_csv(StringIO(response.text))
                
                # Process data
                df.drop(columns=['id','state_code'], inplace=True, errors='ignore')
                df_india = df[df['state_name'] == 'All India'].copy()
                df_india = df_india.drop(columns=['region', 'state_name'], errors='ignore')
                df_india['date'] = pd.to_datetime(df_india['date'])
                df_india = df_india.sort_values('date').reset_index(drop=True)
                
                # Fill missing values
                numeric_columns = ['wind_energy', 'solar_energy', 'other_renewable_energy']
                for col in numeric_columns:
                    if col in df_india.columns:
                        df_india[col] = df_india[col].fillna(0)
                
                # Calculate total if not present
                if 'total_renewable_energy' not in df_india.columns:
                    df_india['total_renewable_energy'] = (
                        df_india['wind_energy'] + 
                        df_india['solar_energy'] + 
                        df_india['other_renewable_energy']
                    )
                
                logging.info(f"Successfully processed {len(df_india)} records")
                return df_india
            else:
                logging.error(f"Failed to fetch data. Status code: {response.status_code}")
                return None
                
        except Exception as e:
            logging.error(f"Error fetching/processing data: {str(e)}")
            return None
    
    def save_to_database(self, df):
        """Save data to database"""
        try:
            conn = sqlite3.connect(self.db_path)
            df.to_sql('renewable_energy_data', conn, if_exists='replace', index=False)
            conn.close()
            logging.info("Data saved to database successfully")
            return True
        except Exception as e:
            logging.error(f"Error saving to database: {str(e)}")
            return False
    
    def get_latest_data(self, days=30):
        """Get latest data from database"""
        try:
            conn = sqlite3.connect(self.db_path)
            query = '''
                SELECT * FROM renewable_energy_data 
                ORDER BY date DESC 
                LIMIT ?
            '''
            df = pd.read_sql_query(query, conn, params=(days,))
            conn.close()
            
            if not df.empty:
                df['date'] = pd.to_datetime(df['date'])
                df = df.sort_values('date').reset_index(drop=True)
            
            return df
        except Exception as e:
            logging.error(f"Error retrieving data: {str(e)}")
            return pd.DataFrame()
    
    def run_pipeline(self):
        """Run the complete pipeline"""
        try:
            logging.info("Starting simple data pipeline...")
            
            # Fetch and process data
            data = self.fetch_and_process_data()
            if data is None:
                return False
            
            # Save to database
            if self.save_to_database(data):
                logging.info("Pipeline completed successfully")
                return True
            else:
                return False
                
        except Exception as e:
            logging.error(f"Pipeline failed: {str(e)}")
            return False

def main():
    """Main function"""
    print("Simple Renewable Energy Data Pipeline")
    print("=" * 40)
    
    pipeline = SimpleRenewableEnergyDataPipeline()
    
    if pipeline.run_pipeline():
        print("✅ Pipeline completed successfully!")
        
        # Show sample data
        latest = pipeline.get_latest_data(5)
        if not latest.empty:
            print("\nLatest 5 records:")
            print(latest[['date', 'wind_energy', 'solar_energy', 'other_renewable_energy']].to_string(index=False))
    else:
        print("❌ Pipeline failed")

if __name__ == "__main__":
    main()
