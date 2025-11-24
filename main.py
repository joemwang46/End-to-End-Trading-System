from data_generator import Generator
from gateway import Gateway
from order_manager import OrderManager
from orderbook import OrderBook
from matching_engine import MatchingEngine
from strategy import MeanReversionStrategy
from order import Order

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

def main():
    generator = Generator()
    gateway = Gateway()
    order_manager = OrderManager()
    orderbook = OrderBook()
    engine = MatchingEngine()
    strategy = MeanReversionStrategy()

    executions = []
    equity_curve = []
    position = 0
    cash = order_manager.capital

    generator.generate()
    generator.clean_data()
    generator.add_features()

    for bar in gateway.stream_prices():

        price = bar.price

        signal = strategy.generate_signal(bar)

        if signal is None or signal == 0:
            equity_curve.append(cash + position * price)
            continue

        if signal == 1:
            order_side = "BUY"
        elif signal == -1:
            order_side = "SELL"

        order = Order(
            symbol="AAPL",
            side=order_side,
            qty=1,
            price=price
        )

        valid, msg = order_manager.validate(order)
        if not valid:
            gateway.log("rejected", order)
            equity_curve.append(cash + position * price)
            continue

        orderbook.add_order(order)
        gateway.log("sent", order)

        synthetic_bid = Order(
            symbol="AAPL", 
            side="BUY", 
            qty=999999, 
            price=price * 0.999
        )
        synthetic_ask = Order(
            symbol="AAPL", 
            side="SELL", 
            qty=999999, 
            price=price * 1.001)
        orderbook.add_order(synthetic_bid)
        orderbook.add_order(synthetic_ask)

        match = orderbook.match()
        if match:
            bid, ask = match
            outcome, fill_price = engine.execute(bid)

            if outcome != "cancelled":
                if bid.side == "BUY":
                    cash -= fill_price * bid.qty
                    position += bid.qty
                else:
                    cash += fill_price * bid.qty
                    position -= bid.qty

                executions.append({
                    "timestamp": bar.timestamp,
                    "order_id": bid.id,
                    "side": bid.side,
                    "price": fill_price,
                    "qty": bid.qty,
                    "cash": cash,
                    "position": position
                })

            gateway.log(outcome, bid)

        equity_curve.append(cash + position * price)

    equity = pd.Series(equity_curve)
    returns = equity.pct_change().dropna()

    final_pnl = equity.iloc[-1] - equity.iloc[0]
    sharpe = np.sqrt(390) * returns.mean() / returns.std() if returns.std() > 0 else 0
    drawdown = (equity - equity.cummax()) / equity.cummax()
    max_drawdown = drawdown.min()

    print("Simulation complete.")
    print(f"Executed trades: {len(executions)}")
    print(f"Final P&L: {final_pnl:.2f}")
    print(f"Sharpe Ratio: {sharpe:.2f}")
    print(f"Max Drawdown: {max_drawdown:.2%}")

    plt.figure(figsize=(10, 4))
    plt.plot(equity)
    plt.title("Equity Curve")
    plt.xlabel("Time")
    plt.ylabel("Portfolio Value")
    plt.savefig("equity_curve.png")

    plt.figure(figsize=(10, 4))
    plt.hist(returns, bins=40)
    plt.title("Returns Distribution")
    plt.savefig("returns_distribution.png")


if __name__ == "__main__":
    main()
