import random

class MatchingEngine:
    def execute(self, order):
        outcome = random.choice(["filled", "partial", "cancelled"])

        if outcome == "cancelled":
            return outcome, None

        fill_price = order.price
        return outcome, fill_price
