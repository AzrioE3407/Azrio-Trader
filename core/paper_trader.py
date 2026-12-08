"""Single-position paper execution with fee-aware PnL and persistent position fields."""
import datetime

from core.database import (
    save_paper_trade,
    update_paper_trade,
    close_paper_trade,
    get_open_trade,
    get_recent_trades,
)

FEE_RATE = 0.001
balance = 1000.0


def _pnl(side, entry, price, qty):
    raw = (price - entry) * qty if side == "LONG" else (entry - price) * qty
    fees = (entry + price) * qty * FEE_RATE
    return raw - fees, fees


def open_trade(side, price, stop_loss, take_profit, quantity=0.0, symbol="BTC/USDT"):
    if get_open_trade():
        return False
    if side not in ("LONG", "SHORT") or min(float(price), float(quantity)) <= 0:
        return False
    entry_fee = float(price) * float(quantity) * FEE_RATE
    save_paper_trade(side, price, stop_loss, take_profit, quantity, entry_fee, symbol)
    return True


def update_position(price):
    trade = get_open_trade()
    if not trade:
        return None
    # paper_trades columns: id, side, entry, current, stop, target, profit,
    # status, open_time, close_time, quantity, fees, close_reason, peak_profit, symbol
    side, entry = trade[1], float(trade[2])
    qty = float(trade[10] or 0)
    pnl, fees = _pnl(side, entry, float(price), qty)
    update_paper_trade(price, pnl, peak_profit=pnl, fees=fees)
    return {
        "side": side,
        "entry": entry,
        "current_price": float(price),
        "quantity": qty,
        "floating_profit": round(pnl, 4),
    }


def close_trade(price, reason):
    trade = get_open_trade()
    if not trade:
        return None
    side, entry = trade[1], float(trade[2])
    qty = float(trade[10] or 0)
    pnl, fees = _pnl(side, entry, float(price), qty)
    close_paper_trade(pnl, reason, fees)
    return {
        "side": side,
        "entry": entry,
        "exit": float(price),
        "quantity": qty,
        "profit": round(pnl, 4),
        "reason": reason,
        "time": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }


def check_trade(price):
    trade = get_open_trade()
    if not trade:
        return None
    side, stop, target = trade[1], float(trade[4]), float(trade[5])
    price = float(price)
    if side == "LONG":
        if price <= stop:
            return close_trade(price, "STOP LOSS")
        if price >= target:
            return close_trade(price, "TAKE PROFIT")
    else:
        if price >= stop:
            return close_trade(price, "STOP LOSS")
        if price <= target:
            return close_trade(price, "TAKE PROFIT")
    return None


def get_status():
    trade = get_open_trade()
    position = None
    if trade:
        position = {
            "side": trade[1],
            "entry": float(trade[2]),
            "current_price": float(trade[3]),
            "stop_loss": float(trade[4]),
            "take_profit": float(trade[5]),
            "profit": float(trade[6]),
            "floating_profit": float(trade[6]),
            "quantity": float(trade[10] or 0),
        }
    return {"balance": balance, "position": position, "trades": get_recent_trades(100)}
