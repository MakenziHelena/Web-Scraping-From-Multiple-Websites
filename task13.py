import yfinance as yf
import pandas as pd
from datetime import datetime

# Define tickers and date range
tickers = [
    'AAPL', 'MSFT', 'GOOGL', 'AMZN', 'TSLA', 'META', 'NVDA', 'JPM', 'JNJ', 'V',
    'PG', 'UNH', 'HD', 'MA', 'PFE', 'BAC', 'DIS', 'ADBE', 'CRM', 'NFLX'
]
start_date = '2020-06-01'
end_date = '2025-06-30'

# Download historical data for all tickers at once
print("Downloading historical data...")
hist_data = yf.download(tickers, period="1y", interval="1d")
print(hist_data.head())

# Process data for each ticker
all_data = pd.DataFrame()

for ticker in tickers:
    print(f"Processing {ticker}...")
    try:
        # Extract data for current ticker
        ticker_data = hist_data.xs(ticker, level=1, axis=1).copy()
        
        # Reset index and clean data
        ticker_data.reset_index(inplace=True)
        ticker_data.dropna(subset=['Date'], inplace=True)
        ticker_data['Date'] = pd.to_datetime(ticker_data['Date'])
        
        # Create month identifier and group by month
        ticker_data['YearMonth'] = ticker_data['Date'].dt.to_period('M')
        grouped = ticker_data.groupby('YearMonth', sort=False)
        
        # Get first trading day of each month
        first_days = grouped.first().reset_index()
        
        # Select required columns
        result = first_days[['Date', 'Open', 'Close', 'Volume']]
        result.insert(0, 'Ticker', ticker)
        
        # Append to main DataFrame
        all_data = pd.concat([all_data, result], ignore_index=True)
        
    except KeyError:
        print(f"No data found for {ticker} - skipping")
    except Exception as e:
        print(f"Error processing {ticker}: {str(e)}")

# Rename columns and format dates
all_data['Date'] = all_data['Date'].dt.strftime('%Y-%m-%d')
all_data.columns = ['Ticker Symbol', 'Date', 'Opening Price', 'Closing Price', 'Trading Volume']

# Save to CSV
csv_filename = f'stock_data_{datetime.now().strftime("%Y%m%d")}.csv'
all_data.to_csv(csv_filename, index=False)

# Print summary
print("\n" + "="*50)
print(f"Data saved to: {csv_filename}")
print(f"Total records: {len(all_data)}")
print(f"Expected records: {len(tickers)} tickers × {all_data['Date'].nunique()} months")
print("="*50)