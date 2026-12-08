# AzrioTrade AI
# Risk Manager v2.0

from math import floor


def calculate_risk(
    balance=1000.0,
    risk_percent=1.0,
    entry_price=0.0,
    stop_loss_percent=2.0,
    reward_ratio=2.0,
    max_position_value=None
):
    """
    Расчёт безопасного размера позиции.

    Возвращает:
    balance
    risk_amount
    entry_price
    stop_loss
    take_profit
    position_size
    position_value
    """

    balance = float(balance)
    risk_percent = float(risk_percent)
    entry_price = float(entry_price)

    if entry_price <= 0:
        return {
            "balance": balance,
            "risk_amount": 0,
            "entry_price": 0,
            "stop_loss": 0,
            "take_profit": 0,
            "position_size": 0,
            "position_value": 0
        }

    risk_amount = balance * (risk_percent / 100)

    stop_distance = entry_price * (stop_loss_percent / 100)

    stop_loss = entry_price - stop_distance

    take_profit = entry_price + stop_distance * reward_ratio

    position_size = risk_amount / stop_distance

    if max_position_value is None:
        max_position_value = balance

    position_value = position_size * entry_price

    if position_value > max_position_value:
        position_value = max_position_value
        position_size = position_value / entry_price

    position_size = floor(position_size * 1000000) / 1000000

    return {
        "balance": round(balance, 2),
        "risk_amount": round(risk_amount, 2),
        "entry_price": round(entry_price, 2),
        "stop_loss": round(stop_loss, 2),
        "take_profit": round(take_profit, 2),
        "position_size": round(position_size, 6),
        "position_value": round(position_value, 2)
    }


if __name__ == "__main__":

    result = calculate_risk(
        balance=1000,
        risk_percent=1,
        entry_price=48000
    )

    print("🛡 AzrioTrade Risk Manager v2.0")
    print("-" * 50)

    for key, value in result.items():
        print(f"{key}: {value}")