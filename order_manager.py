# order_manager.py
from risk_engine import RiskEngine
from order import Order

class OrderManager:
    def __init__(self, initial_capital=100000, max_position=1000, max_orders_per_min=20):
        self.capital = initial_capital
        self.max_position = max_position
        self.max_orders_per_min = max_orders_per_min
        self.orders_this_minute = 0
        self.risk_engine = RiskEngine(max_position=self.max_position)

    def validate(self, order: Order):
        """
        Calls the RiskEngine to validate the order.
        Also checks capital sufficiency.
        """
        if not self.risk_engine.check(order):
            return False, "Risk check failed"

        if order.side == "BUY":
            cost = order.qty * order.price
            if cost > self.capital:
                return False, "Insufficient capital"

        return True, "Order approved"

    def execute_fill(self, order, fill_price):
        """
        Adjust capital / position after execution
        """
        if order.side == "BUY":
            self.capital -= fill_price * order.qty
        else:
            self.capital += fill_price * order.qty
