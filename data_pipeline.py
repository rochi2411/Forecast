import pandas as pd
import numpy as np
import requests
from io import StringIO
import sqlite3
from datetime import datetime, timedelta
import schedule
import time
import logging
import os

# Set up logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('data_pipeline.log'),
        logging.StreamHandler()
    ]
)

class RenewableEnergyDataPipeline:
    """
    Data pipeline for renewable energy data management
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
            
            # Create table for renewable energy data
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS renewable_energy_data (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    date DATE UNIQUE,
                    wind_energy REAL,
                    solar_energy REAL,
                    other_renewable_energy REAL,
                    total_renewable_energy REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create table for data quality metrics
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS data_quality_metrics (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    check_date DATE,
                    total_records INTEGER,
                    missing_values INTEGER,
                    data_completeness REAL,
                    last_update_date DATE,
                    quality_score REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Create table for forecast performance tracking
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS forecast_performance (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    energy_type TEXT,
                    forecast_date DATE,
                    actual_value REAL,
                    predicted_value REAL,
                    absolute_error REAL,
                    percentage_error REAL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            conn.close()
            logging.info("Database setup completed successfully")
            
        except Exception as e:
            logging.error(f"Error setting up database: {str(e)}")
    
    def fetch_raw_data(self):
        """Fetch raw data from the API"""
        try:
            logging.info("Fetching data from API...")
            response = requests.get(self.data_url, timeout=30)
            
            if response.status_code == 200:
                df = pd.read_csv(StringIO(response.text))
                logging.info(f"Successfully fetched {len(df)} records")
                return df
            else:
                logging.error(f"Failed to fetch data. Status code: {response.status_code}")
                return None
                
        except Exception as e:
            logging.error(f"Error fetching data: {str(e)}")
            return None
    
    def clean_and_process_data(self, df):
        """Clean and process the raw data"""
        try:
            logging.info("Processing and cleaning data...")
            
            # Drop unnecessary columns
            columns_to_drop = ['id', 'state_code']
            df = df.drop(columns=[col for col in columns_to_drop if col in df.columns])
            
            # Filter for All India data
            df_india = df[df['state_name'] == 'All India'].copy()
            
            # Drop region and state_name columns
            df_india = df_india.drop(columns=['region', 'state_name'], errors='ignore')
            
            # Convert date column
            df_india['date'] = pd.to_datetime(df_india['date'])
            
            # Sort by date
            df_india = df_india.sort_values('date').reset_index(drop=True)
            
            # Handle missing values
            numeric_columns = ['wind_energy', 'solar_energy', 'other_renewable_energy', 'total_renewable_energy']
            for col in numeric_columns:
                if col in df_india.columns:
                    # Fill missing values with interpolation
                    df_india[col] = df_india[col].interpolate(method='linear')
                    # Fill any remaining NaN values with 0
                    df_india[col] = df_india[col].fillna(0)
            
            # Calculate total renewable energy if not present
            if 'total_renewable_energy' not in df_india.columns:
                df_india['total_renewable_energy'] = (
                    df_india['wind_energy'] + 
                    df_india['solar_energy'] + 
                    df_india['other_renewable_energy']
                )
            
            # Remove duplicates
            df_india = df_india.drop_duplicates(subset=['date'])
            
            logging.info(f"Data processed successfully. Final dataset: {len(df_india)} records")
            return df_india
            
        except Exception as e:
            logging.error(f"Error processing data: {str(e)}")
            return None
    
    def validate_data_quality(self, df):
        """Validate data quality and generate metrics"""
        try:
            logging.info("Validating data quality...")
            
            total_records = len(df)
            missing_values = df.isnull().sum().sum()
            data_completeness = ((total_records * len(df.columns) - missing_values) / 
                               (total_records * len(df.columns))) * 100
            
            # Check for data freshness
            last_date = df['date'].max()
            days_since_last_update = (datetime.now() - last_date).days
            
            # Calculate quality score
            freshness_score = max(0, 100 - days_since_last_update * 2)  # Penalty for old data
            completeness_score = data_completeness
            quality_score = (freshness_score + completeness_score) / 2
            
            quality_metrics = {
                'total_records': total_records,
                'missing_values': missing_values,
                'data_completeness': data_completeness,
                'last_update_date': last_date,
                'quality_score': quality_score,
                'days_since_last_update': days_since_last_update
            }
            
            logging.info(f"Data quality metrics: {quality_metrics}")
            return quality_metrics
            
        except Exception as e:
            logging.error(f"Error validating data quality: {str(e)}")
            return None
    
    def save_to_database(self, df):
        """Save processed data to database"""
        try:
            logging.info("Saving data to database...")
            
            conn = sqlite3.connect(self.db_path)
            
            # Save main data (replace existing data)
            df.to_sql('renewable_energy_data', conn, if_exists='replace', index=False)
            
            conn.close()
            logging.info("Data saved to database successfully")
            return True
            
        except Exception as e:
            logging.error(f"Error saving data to database: {str(e)}")
            return False
    
    def save_quality_metrics(self, metrics):
        """Save data quality metrics to database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO data_quality_metrics 
                (check_date, total_records, missing_values, data_completeness, 
                 last_update_date, quality_score)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                datetime.now().date(),
                metrics['total_records'],
                metrics['missing_values'],
                metrics['data_completeness'],
                metrics['last_update_date'],
                metrics['quality_score']
            ))
            
            conn.commit()
            conn.close()
            logging.info("Quality metrics saved successfully")
            
        except Exception as e:
            logging.error(f"Error saving quality metrics: {str(e)}")
    
    def get_latest_data(self, days=30):
        """Retrieve latest data from database"""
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
            logging.error(f"Error retrieving data from database: {str(e)}")
            return pd.DataFrame()
    
    def get_data_quality_history(self):
        """Get data quality metrics history"""
        try:
            conn = sqlite3.connect(self.db_path)
            
            query = '''
                SELECT * FROM data_quality_metrics 
                ORDER BY check_date DESC 
                LIMIT 30
            '''
            
            df = pd.read_sql_query(query, conn)
            conn.close()
            
            return df
            
        except Exception as e:
            logging.error(f"Error retrieving quality metrics: {str(e)}")
            return pd.DataFrame()
    
    def run_pipeline(self):
        """Run the complete data pipeline"""
        try:
            logging.info("Starting data pipeline execution...")
            
            # Step 1: Fetch raw data
            raw_data = self.fetch_raw_data()
            if raw_data is None:
                logging.error("Pipeline failed: Could not fetch raw data")
                return False
            
            # Step 2: Clean and process data
            processed_data = self.clean_and_process_data(raw_data)
            if processed_data is None:
                logging.error("Pipeline failed: Could not process data")
                return False
            
            # Step 3: Validate data quality
            quality_metrics = self.validate_data_quality(processed_data)
            if quality_metrics is None:
                logging.error("Pipeline failed: Could not validate data quality")
                return False
            
            # Step 4: Save to database
            if not self.save_to_database(processed_data):
                logging.error("Pipeline failed: Could not save data to database")
                return False
            
            # Step 5: Save quality metrics
            self.save_quality_metrics(quality_metrics)
            
            logging.info("Data pipeline completed successfully")
            return True
            
        except Exception as e:
            logging.error(f"Pipeline execution failed: {str(e)}")
            return False
    
    def schedule_pipeline(self, interval_hours=24):
        """Schedule the pipeline to run at regular intervals"""
        logging.info(f"Scheduling pipeline to run every {interval_hours} hours")
        
        schedule.every(interval_hours).hours.do(self.run_pipeline)
        
        while True:
            schedule.run_pending()
            time.sleep(3600)  # Check every hour
    
    def export_data(self, format='csv', filename=None):
        """Export data to various formats"""
        try:
            conn = sqlite3.connect(self.db_path)
            df = pd.read_sql_query('SELECT * FROM renewable_energy_data ORDER BY date', conn)
            conn.close()
            
            if filename is None:
                timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
                filename = f'renewable_energy_export_{timestamp}'
            
            if format.lower() == 'csv':
                df.to_csv(f'{filename}.csv', index=False)
                logging.info(f"Data exported to {filename}.csv")
            elif format.lower() == 'excel':
                df.to_excel(f'{filename}.xlsx', index=False)
                logging.info(f"Data exported to {filename}.xlsx")
            elif format.lower() == 'json':
                df.to_json(f'{filename}.json', orient='records', date_format='iso')
                logging.info(f"Data exported to {filename}.json")
            
            return True
            
        except Exception as e:
            logging.error(f"Error exporting data: {str(e)}")
            return False

def main():
    """Main function to run the data pipeline"""
    print("Renewable Energy Data Pipeline")
    print("=" * 40)
    
    # Initialize pipeline
    pipeline = RenewableEnergyDataPipeline()
    
    # Run pipeline once
    print("Running data pipeline...")
    success = pipeline.run_pipeline()
    
    if success:
        print("Pipeline completed successfully!")
        
        # Show latest data
        latest_data = pipeline.get_latest_data(10)
        if not latest_data.empty:
            print("\nLatest 10 records:")
            print(latest_data[['date', 'wind_energy', 'solar_energy', 'other_renewable_energy']].to_string(index=False))
        
        # Show quality metrics
        quality_history = pipeline.get_data_quality_history()
        if not quality_history.empty:
            print(f"\nLatest data quality score: {quality_history.iloc[0]['quality_score']:.1f}/100")
        
        # Export data
        # pipeline.export_data('csv', 'latest_renewable_energy_data')
        
    else:
        print("Pipeline failed. Check logs for details.")

if __name__ == "__main__":
    main()
