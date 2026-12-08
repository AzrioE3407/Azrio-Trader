"""Confluence score (0-100); deliberately NOT a win probability."""
def calculate_confidence(price, ema, rsi, signal, timeframes=None):
    score, reasons = 0, []
    if not all(isinstance(x, (int, float)) for x in (price, ema, rsi)):
        return {"confidence": 0, "score": 0, "is_probability": False, "reasons": ["Некорректные данные"]}
    direction = "BULL" if signal == "BUY" else "BEAR" if signal == "SELL" else "NEUTRAL"
    if (direction == "BULL" and price > ema) or (direction == "BEAR" and price < ema):
        score += 20; reasons.append("Цена согласуется с направлением сигнала")
    else:
        reasons.append("Нет подтверждения цены относительно EMA")
    if (direction == "BULL" and 40 <= rsi <= 65) or (direction == "BEAR" and 35 <= rsi <= 60):
        score += 15; reasons.append("RSI не находится в экстремальной зоне")
    else:
        reasons.append("RSI не подтверждает безопасный импульс")
    if timeframes:
        aligned = sum(v.get("trend") == direction for v in timeframes.values())
        score += round(45 * aligned / max(len(timeframes), 1))
        reasons.append(f"Согласование таймфреймов: {aligned}/{len(timeframes)}")
    if signal in ("BUY", "SELL"): score += 20
    return {"confidence": min(score, 100), "score": min(score, 100), "is_probability": False, "reasons": reasons}
