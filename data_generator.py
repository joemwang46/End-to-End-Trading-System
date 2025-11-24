import yfinance as yf
import pandas as pd

class Generator:
    def generate(self, symbol="AAPL", period="7d", interval="1m"):
        data = yf.download(tickers=symbol, period=period, interval=interval)
        data = data.reset_index()
        data = data[['Datetime', 'Open', 'High', 'Low', 'Close', 'Volume']]
        data.columns = ['datetime', 'open', 'high', 'low', 'close', 'volume']
        data.to_csv('market_data.csv')
        return data
    
    def clean_data(self, file_path='market_data.csv'):
        data = pd.read_csv(file_path, index_col=0)
        data = data.dropna()
        data['datetime'] = pd.to_datetime(data['datetime'])
        data.drop_duplicates(subset=["datetime"], inplace=True)
        data.set_index('datetime', inplace=True)
        data.sort_index(inplace=True)
        data.to_csv('market_data_cleaned.csv')
        return data
    
    def add_features(self, file_path='market_data_cleaned.csv'):
        data = pd.read_csv(file_path)
        
        data['datetime'] = pd.to_datetime(data['datetime'])
        data.set_index('datetime', inplace=True)
        data.sort_index(inplace=True)

        data['return'] = data['close'].pct_change()

        data['ma_5'] = data['close'].rolling(window=5).mean()
        data['ma_20'] = data['close'].rolling(window=20).mean()
        data['ma_50'] = data['close'].rolling(window=50).mean()

        data['realized_vol_20'] = data['return'].rolling(window=20).std()
        data['realized_vol_50'] = data['return'].rolling(window=50).std()

        data['rolling_high_20'] = data['high'].rolling(window=20).max()
        data['rolling_low_20'] = data['low'].rolling(window=20).min()

        data.to_csv('market_data_cleaned.csv')

        return data

