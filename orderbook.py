# orderbook.py
import heapq
from order import Order

class OrderBook:
    def __init__(self):
        self.bids = []
        self.asks = []
        self.order_id_counter = 0

    def add_order(self, order: Order):
        if order.side == "BUY":
            heapq.heappush(self.bids, (-order.price, self.order_id_counter, order))
        else:
            heapq.heappush(self.asks, (order.price, self.order_id_counter, order))

        self.order_id_counter += 1

    def match(self):
        if not self.bids or not self.asks:
            return None

        best_bid_price, _, bid_order = self.bids[0]
        best_ask_price, _, ask_order = self.asks[0]

        best_bid_price = -best_bid_price

        if best_bid_price >= best_ask_price:
            heapq.heappop(self.bids)
            heapq.heappop(self.asks)
            return bid_order, ask_order

        return None
