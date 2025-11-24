from models import MarketDataPoint, Strategy

class MeanReversionStrategy(Strategy):
    def __init__(self, lookback_window=20, threshold=0.01):
        self._lookback = lookback_window
        self._threshold = threshold
        self._prices = []

    def generate_signal(self, tick: MarketDataPoint):
        self._prices.append(tick.price)
        if len(self._prices) < self._lookback:
            return 0

        recent = self._prices[-self._lookback:]
        mean = sum(recent) / len(recent)
        deviation = (tick.price - mean) / mean

        if deviation > self._threshold:
            return -1
        elif deviation < -self._threshold:
            return 1
        else:
            return 0 