"""
TradeTrack - Beginner-friendly Stock Portfolio & Trading Tracker
------------------------------------------------------------
Run with: python tradetrack.py

Educational tracker only. Prices are manually entered/sample values;
this program does not connect to a live market feed or broker.
"""

import csv
import json
import os
from datetime import datetime

DATA_FILE = "tradetrack_data.json"
CSV_FILE = "tradetrack_export.csv"

# Example/manual prices. Update these values before using for calculations.
STOCK_PRICES = {
    "AAPL": 180.00,
    "TSLA": 250.00,
    "MSFT": 400.00,
    "GOOGL": 170.00,
    "NVDA": 140.00,
    "AMZN": 190.00,
    "META": 550.00,
}


def money(value):
    return f"${value:,.2f}"


def ask_float(prompt, minimum=None):
    while True:
        try:
            value = float(input(prompt).strip())
            if minimum is not None and value < minimum:
                print(f"Please enter a number greater than or equal to {minimum}.")
                continue
            return value
        except ValueError:
            print("Please enter a valid number (example: 125.50).")


def ask_int(prompt, minimum=1):
    while True:
        try:
            value = int(input(prompt).strip())
            if value < minimum:
                print(f"Please enter an integer of at least {minimum}.")
                continue
            return value
        except ValueError:
            print("Please enter a whole number (example: 3).")


def load_data():
    if not os.path.exists(DATA_FILE):
        return {"trades": [], "next_id": 1}
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
        data.setdefault("trades", [])
        data.setdefault("next_id", 1)
        return data
    except (json.JSONDecodeError, OSError):
        print("Couldn't read saved data. Starting with an empty tracker.")
        return {"trades": [], "next_id": 1}


def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2)


def get_price(symbol):
    symbol = symbol.upper().strip()
    if symbol in STOCK_PRICES:
        print(f"Sample/manual price for {symbol}: {money(STOCK_PRICES[symbol])}")
        use_price = input("Use this price? (Y/N): ").strip().upper()
        if use_price == "Y":
            return STOCK_PRICES[symbol]
    return ask_float(f"Enter current/manual price for {symbol}: ", minimum=0)


def add_trade(data):
    print("\n--- Add a trade ---")
    symbol = input("Ticker symbol (e.g., AAPL): ").strip().upper()
    if not symbol:
        print("Ticker cannot be blank.")
        return

    side = input("Trade side - LONG or SHORT: ").strip().upper()
    while side not in ("LONG", "SHORT"):
        side = input("Please enter LONG or SHORT: ").strip().upper()

    quantity = ask_int("Quantity (shares): ")
    entry = ask_float("Entry price per share: ", minimum=0)
    current = get_price(symbol)
    stop = ask_float("Stop-loss price (enter 0 if not set): ", minimum=0)
    target = ask_float("Target price (enter 0 if not set): ", minimum=0)
    fees = ask_float("Estimated total fees/commission (0 if none): ", minimum=0)
    strategy = input("Strategy/setup (optional): ").strip()
    notes = input("Notes (optional): ").strip()

    # P&L direction: LONG profits if price rises; SHORT profits if price falls.
    if side == "LONG":
        unrealized = (current - entry) * quantity - fees
        risk_per_share = max(entry - stop, 0) if stop else 0
        reward_per_share = max(target - entry, 0) if target else 0
    else:
        unrealized = (entry - current) * quantity - fees
        risk_per_share = max(stop - entry, 0) if stop else 0
        reward_per_share = max(entry - target, 0) if target else 0

    risk_amount = risk_per_share * quantity
    reward_amount = reward_per_share * quantity
    rr = (reward_amount / risk_amount) if risk_amount > 0 else None

    trade = {
        "id": data["next_id"],
        "date_opened": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "symbol": symbol,
        "side": side,
        "quantity": quantity,
        "entry": entry,
        "current_price": current,
        "stop_loss": stop,
        "target": target,
        "fees": fees,
        "strategy": strategy,
        "notes": notes,
        "status": "OPEN",
        "exit_price": None,
        "date_closed": None,
        "realized_pnl": None,
        "unrealized_pnl": unrealized,
        "risk_amount": risk_amount,
        "reward_amount": reward_amount,
        "risk_reward": rr,
    }
    data["trades"].append(trade)
    data["next_id"] += 1
    save_data(data)

    print("\nTrade added and saved!")
    print(f"Trade ID: {trade['id']} | {symbol} {side}")
    print(f"Estimated unrealized P&L: {money(unrealized)}")
    if rr is not None:
        print(f"Risk/reward ratio: 1:{rr:.2f}")
    elif stop == 0 or target == 0:
        print("Risk/reward not calculated (set both stop-loss and target).")


def calculate_pnl(trade, price):
    direction = 1 if trade["side"] == "LONG" else -1
    return (price - trade["entry"]) * trade["quantity"] * direction - trade.get("fees", 0)


def refresh_prices(data):
    open_trades = [t for t in data["trades"] if t["status"] == "OPEN"]
    if not open_trades:
        print("No open trades to update.")
        return
    print("\n--- Update current prices ---")
    symbols = sorted(set(t["symbol"] for t in open_trades))
    for symbol in symbols:
        price = get_price(symbol)
        for trade in open_trades:
            if trade["symbol"] == symbol:
                trade["current_price"] = price
                trade["unrealized_pnl"] = calculate_pnl(trade, price)
    save_data(data)
    print("Prices updated and saved.")


def close_trade(data):
    open_trades = [t for t in data["trades"] if t["status"] == "OPEN"]
    if not open_trades:
        print("There are no open trades.")
        return
    show_trades(open_trades)
    trade_id = ask_int("Enter the Trade ID to close: ")
    trade = next((t for t in open_trades if t["id"] == trade_id), None)
    if not trade:
        print("Trade ID not found among open trades.")
        return
    exit_price = ask_float("Exit price per share: ", minimum=0)
    extra_fees = ask_float("Additional exit fees/commission: ", minimum=0)
    direction = 1 if trade["side"] == "LONG" else -1
    pnl = (exit_price - trade["entry"]) * trade["quantity"] * direction
    pnl -= trade.get("fees", 0) + extra_fees
    trade["status"] = "CLOSED"
    trade["exit_price"] = exit_price
    trade["date_closed"] = datetime.now().strftime("%Y-%m-%d %H:%M")
    trade["realized_pnl"] = pnl
    trade["unrealized_pnl"] = 0
    trade["fees"] = trade.get("fees", 0) + extra_fees
    save_data(data)
    print(f"Trade closed. Realized P&L: {money(pnl)}")


def show_trades(trades):
    if not trades:
        print("No trades recorded yet.")
        return
    print("\n" + "-" * 100)
    print(f"{'ID':<4} {'Ticker':<8} {'Side':<6} {'Qty':>5} {'Entry':>12} {'Current/Exit':>14} {'P&L':>13} {'Status':<8}")
    print("-" * 100)
    for t in trades:
        price = t["exit_price"] if t["status"] == "CLOSED" else t["current_price"]
        pnl = t["realized_pnl"] if t["status"] == "CLOSED" else t["unrealized_pnl"]
        print(f"{t['id']:<4} {t['symbol']:<8} {t['side']:<6} {t['quantity']:>5} "
              f"{t['entry']:>12.2f} {price:>14.2f} {pnl:>13.2f} {t['status']:<8}")
    print("-" * 100)


def portfolio_summary(data):
    trades = data["trades"]
    open_trades = [t for t in trades if t["status"] == "OPEN"]
    closed_trades = [t for t in trades if t["status"] == "CLOSED"]
    invested = sum(t["entry"] * t["quantity"] for t in open_trades)
    unrealized = sum(t.get("unrealized_pnl", 0) for t in open_trades)
    realized = sum(t.get("realized_pnl", 0) for t in closed_trades)
    wins = sum(1 for t in closed_trades if t.get("realized_pnl", 0) > 0)
    losses = sum(1 for t in closed_trades if t.get("realized_pnl", 0) < 0)
    win_rate = (wins / len(closed_trades) * 100) if closed_trades else 0

    print("\n========== PORTFOLIO OVERVIEW ==========")
    print(f"Trades recorded:       {len(trades)}")
    print(f"Open trades:           {len(open_trades)}")
    print(f"Closed trades:         {len(closed_trades)}")
    print(f"Capital in open trades:{money(invested):>14}")
    print(f"Realized P&L:          {money(realized):>14}")
    print(f"Unrealized P&L:        {money(unrealized):>14}")
    print(f"Combined P&L:          {money(realized + unrealized):>14}")
    print(f"Closed-trade win rate: {win_rate:.1f}% ({wins} wins / {losses} losses)")
    print("=======================================")


def risk_calculator():
    print("\n--- Position & risk calculator ---")
    side = input("Trade side - LONG or SHORT: ").strip().upper()
    while side not in ("LONG", "SHORT"):
        side = input("Please enter LONG or SHORT: ").strip().upper()
    entry = ask_float("Entry price: ", minimum=0)
    stop = ask_float("Stop-loss price: ", minimum=0)
    target = ask_float("Target price: ", minimum=0)
    quantity = ask_int("Quantity: ")

    if side == "LONG":
        risk_per_share = entry - stop
        reward_per_share = target - entry
    else:
        risk_per_share = stop - entry
        reward_per_share = entry - target

    risk = risk_per_share * quantity
    reward = reward_per_share * quantity
    if risk_per_share <= 0 or reward_per_share <= 0:
        print("Check your levels: stop-loss and target do not match the selected trade side.")
        return
    print(f"Potential risk:   {money(risk)}")
    print(f"Potential reward: {money(reward)}")
    print(f"Risk/reward:      1:{reward / risk:.2f}")
    print("This is a scenario estimate, not a guarantee. Gaps/slippage can exceed stop-loss risk.")


def export_csv(data):
    fields = [
        "id", "date_opened", "date_closed", "symbol", "side", "quantity",
        "entry", "current_price", "stop_loss", "target", "fees", "status",
        "exit_price", "realized_pnl", "unrealized_pnl", "strategy", "notes"
    ]
    with open(CSV_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fields)
        writer.writeheader()
        for trade in data["trades"]:
            writer.writerow({key: trade.get(key, "") for key in fields})
    print(f"Exported {len(data['trades'])} trade(s) to {CSV_FILE}")


def main():
    data = load_data()
    while True:
        print("""
=========================================
        TradeTrack - Portfolio Tracker
=========================================
1. Portfolio overview
2. Add a trade
3. Update current prices
4. View all trades
5. Close a trade
6. Position & risk calculator
7. Export trades to CSV
8. Exit
""")
        choice = input("Choose an option (1-8): ").strip()
        if choice == "1":
            portfolio_summary(data)
        elif choice == "2":
            add_trade(data)
        elif choice == "3":
            refresh_prices(data)
        elif choice == "4":
            show_trades(data["trades"])
        elif choice == "5":
            close_trade(data)
        elif choice == "6":
            risk_calculator()
        elif choice == "7":
            export_csv(data)
        elif choice == "8":
            save_data(data)
            print("Your data is saved. Goodbye!")
            break
        else:
            print("Invalid choice. Please select a number from 1 to 8.")


if __name__ == "__main__":
    main()
