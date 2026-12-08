"""Position sizing with a hard 1% risk ceiling and notional cap."""
from math import floor, isfinite
def calculate_risk(balance=1000.0, risk_percent=1.0, entry_price=0.0, stop_loss_percent=1.5,
                    reward_ratio=2.0, max_position_value=None, side="LONG"):
    values = [float(balance), float(risk_percent), float(entry_price), float(stop_loss_percent), float(reward_ratio)]
    balance, risk_percent, entry_price, stop_loss_percent, reward_ratio = values
    if not all(isfinite(x) for x in values) or balance <= 0 or entry_price <= 0:
        raise ValueError("Баланс и цена должны быть положительными конечными числами")
    if not 0 < risk_percent <= 1: raise ValueError("Риск на сделку должен быть в диапазоне (0, 1]%")
    if not 0 < stop_loss_percent < 100 or reward_ratio <= 0: raise ValueError("Некорректные параметры SL/TP")
    side = side.upper()
    if side not in ("LONG", "SHORT"): raise ValueError("side должен быть LONG или SHORT")
    cap = balance if max_position_value is None else min(float(max_position_value), balance)
    if not isfinite(cap) or cap <= 0: raise ValueError("Лимит позиции должен быть положительным")
    risk_amount = balance * risk_percent / 100
    distance = entry_price * stop_loss_percent / 100
    quantity = floor(min(risk_amount / distance, cap / entry_price) * 1_000_000_000) / 1_000_000_000
    if quantity <= 0: raise ValueError("Размер позиции после округления равен нулю")
    stop = entry_price - distance if side == "LONG" else entry_price + distance
    target = entry_price + distance * reward_ratio if side == "LONG" else entry_price - distance * reward_ratio
    notional = quantity * entry_price
    return {"balance": round(balance, 2), "risk_amount": round(risk_amount, 2), "entry_price": entry_price,
            "stop_loss": round(stop, 8), "take_profit": round(target, 8), "position_size": quantity,
            "position_value": round(notional, 2), "max_loss_before_fees": round(min(risk_amount, quantity * distance), 2),
            "risk_percent": risk_percent, "side": side}
