"""Conservative multi-timeframe market analysis. Scores are not probabilities."""
from __future__ import annotations
import ccxt
import pandas as pd
import ta

TIMEFRAMES = ("1m", "3m", "5m", "15m", "1h", "4h", "6h", "1d", "1w")
MIN_CANDLES = 80

def _analyze_frame(rows):
    if not rows or len(rows) < MIN_CANDLES:
        raise ValueError("Недостаточно свечей для анализа")
    frame = pd.DataFrame(rows, columns=("time", "open", "high", "low", "close", "volume"))
    # Последняя свеча может быть незакрытой — используем только предыдущую.
    frame = frame.iloc[:-1].copy()
    if len(frame) < 60:
        raise ValueError("Недостаточно закрытых свечей")
    close = frame["close"].astype(float)
    ema20 = ta.trend.ema_indicator(close, window=20)
    ema50 = ta.trend.ema_indicator(close, window=50)
    rsi = ta.momentum.rsi(close, window=14)
    atr = ta.volatility.average_true_range(frame["high"], frame["low"], close, window=14)
    volume_mean = frame["volume"].rolling(20).mean()
    values = (close.iloc[-1], ema20.iloc[-1], ema50.iloc[-1], rsi.iloc[-1], atr.iloc[-1], volume_mean.iloc[-1])
    if any(pd.isna(v) for v in values):
        raise ValueError("Индикаторы содержат пустые значения")
    price, fast, slow, rsi_value, atr_value, avg_volume = map(float, values)
    direction = "BULL" if price > fast > slow else "BEAR" if price < fast < slow else "NEUTRAL"
    return {"price": price, "ema20": fast, "ema50": slow, "rsi": rsi_value,
            "atr": atr_value, "volume_ratio": float(frame["volume"].iloc[-1]) / avg_volume if avg_volume > 0 else 0,
            "trend": direction, "candle_time": int(frame["time"].iloc[-1])}

def get_signal(symbol="BTC/USDT", exchange=None):
    exchange = exchange or ccxt.binance({"enableRateLimit": True, "timeout": 15000})
    results, errors = {}, {}
    for timeframe in TIMEFRAMES:
        try:
            rows = exchange.fetch_ohlcv(symbol, timeframe=timeframe, limit=120)
            results[timeframe] = _analyze_frame(rows)
        except Exception as exc:
            errors[timeframe] = f"{type(exc).__name__}: {exc}"
    if errors:
        return {"symbol": symbol, "signal": "WAIT", "price": results.get("1h", {}).get("price", 0.0),
                "timeframes": results, "errors": errors, "data_complete": False,
                "reason": "Нет полного набора закрытых таймфреймов"}
    bull = sum(v["trend"] == "BULL" for v in results.values())
    bear = sum(v["trend"] == "BEAR" for v in results.values())
    high_tf = (results["4h"]["trend"], results["1d"]["trend"], results["1w"]["trend"])
    signal = "WAIT"
    if bull >= 7 and all(x == "BULL" for x in high_tf) and results["1h"]["rsi"] < 70:
        signal = "BUY"
    elif bear >= 7 and all(x == "BEAR" for x in high_tf) and results["1h"]["rsi"] > 30:
        signal = "SELL"
    base = results["1h"]
    return {"symbol": symbol, "price": round(base["price"], 8), "ema": round(base["ema20"], 8),
            "rsi": round(base["rsi"], 2), "signal": signal, "timeframes": results,
            "data_complete": True, "bullish_frames": bull, "bearish_frames": bear,
            "reason": "MTF consensus" if signal != "WAIT" else "Нет согласованного MTF-сигнала"}
