import sys
import os
sys.path.append(os.path.dirname(__file__))

from data_loader import load_historical_analytics

# Test the function
datasets_dir = os.path.join(os.path.dirname(__file__), 'datasets')
print(f"Datasets directory: {datasets_dir}")
print(f"Directory exists: {os.path.exists(datasets_dir)}")

csv_path = os.path.join(datasets_dir, 'analytics_historical.csv')
print(f"CSV path: {csv_path}")
print(f"CSV exists: {os.path.exists(csv_path)}")

# Test loading data
for period in ['today', 'week', 'month', 'year']:
    print(f"\n--- Testing period: {period} ---")
    data = load_historical_analytics(datasets_dir, period)
    if data:
        print(f"Data loaded successfully: {bool(data)}")
        print(f"Availability rate: {data.get('availability_rate', 'N/A')}")
        print(f"Service ready: {data.get('service_ready', 'N/A')}")
        print(f"Period info: {data.get('period_info', 'N/A')}")
    else:
        print("No data loaded")
