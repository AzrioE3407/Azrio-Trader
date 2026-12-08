# AzrioTrade AI
# Модуль оценки уверенности сигнала

def calculate_confidence(price, ema, rsi, signal):

    score = 0
    reasons = []

    # Проверка тренда
    if price > ema:
        score += 40
        reasons.append("✓ Цена выше EMA (тренд вверх)")

    elif price < ema:
        score += 40
        reasons.append("✓ Цена ниже EMA (тренд вниз)")

    else:
        reasons.append("• Цена около EMA")


    # Проверка RSI
    if 40 <= rsi <= 65:
        score += 30
        reasons.append("✓ RSI в нормальной зоне")

    elif rsi < 30:
        score += 20
        reasons.append("✓ Возможная перепроданность")

    elif rsi > 70:
        score += 10
        reasons.append("⚠ RSI показывает перекупленность")


    # Проверка сигнала
    if signal in ["BUY", "SELL"]:
        score += 30
        reasons.append("✓ Есть направленный сигнал")

    else:
        score += 10
        reasons.append("• Нет сильного сигнала")


    if score > 100:
        score = 100


    return {
        "confidence": score,
        "reasons": reasons
    }


if __name__ == "__main__":

    result = calculate_confidence(
        price=47529,
        ema=47334,
        rsi=55,
        signal="BUY"
    )

    print("🤖 AzrioTrade Confidence Engine")
    print("-" * 40)

    print(
        f"Уверенность: {result['confidence']}%"
    )

    print("\nПричины:")

    for reason in result["reasons"]:
        print(reason)