from datetime import datetime
from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass(frozen=True)
class MarketDataPoint:
    timestamp: datetime
    price: float

class Strategy(ABC):
    @abstractmethod
    def generate_signal(self, tick: MarketDataPoint) -> list:
        pass
