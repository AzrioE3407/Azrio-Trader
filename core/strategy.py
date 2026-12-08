# AzrioTrade AI
# Модуль анализа рынка

import ccxt
import pandas as pd
import ta


def get_signal(symbol="BTC/USDT"):
    exchange = ccxt.binance()

    # Получаем последние 100 свечей (1 час)
    candles = exchange.fetch_ohlcv(
        symbol,
        timeframe="1h",
        limit=100
    )

    df = pd.DataFrame(
        candles,
        columns=[
            "time",
            "open",
            "high",
            "low",
            "close",
            "volume"
        ]
    )

    # Индикаторы
    df["ema"] = ta.trend.ema_indicator(
        df["close"],
        window=20
    )

    df["rsi"] = ta.momentum.rsi(
        df["close"],
        window=14
    )

    last = df.iloc[-1]

    price = last["close"]
    ema = last["ema"]
    rsi = last["rsi"]

    # Простая логика принятия решения
    if price > ema and rsi < 70:
        signal = "BUY"

    elif price < ema and rsi > 30:
        signal = "SELL"

    else:
        signal = "HOLD"

    return {
        "price": round(price, 2),
        "ema": round(ema, 2),
        "rsi": round(rsi, 2),
        "signal": signal
    }


if __name__ == "__main__":
    result = get_signal()

    print("📊 AzrioTrade Market Analysis")
    print("-" * 40)

    for key, value in result.items():
        print(f"{key}: {value}")