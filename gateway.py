# gateway.py
import csv
import time
from models import MarketDataPoint

class Gateway:
    def __init__(self, data_file='market_data_cleaned.csv', log_file='order_log.csv'):
        self.data_file = data_file
        self.log_file = log_file

        # create/overwrite log
        with open(self.log_file, 'w') as f:
            writer = csv.writer(f)
            writer.writerow(["timestamp", "event", "order_id", "side", "qty", "price"])

    def stream_prices(self):
        import pandas as pd
        df = pd.read_csv(self.data_file)
        for _, row in df.iterrows():
            data_point = MarketDataPoint
            data_point.timestamp = row['datetime']
            data_point.price = row['close']
            yield data_point
            time.sleep(0.001)  # throttle for realism

    def log(self, event, order):
        with open(self.log_file, 'a') as f:
            writer = csv.writer(f)
            writer.writerow([
                time.time(),
                event,
                order.id,
                order.side,
                order.qty,
                order.price
            ])
