# AzrioTrade AI
# Главный управляющий модуль


import sys
import datetime

from core.strategy import get_signal
from core.database import init_database, save_analysis
from core.risk import calculate_risk
from core.confidence import calculate_confidence
from core.decision import make_decision
from core.logger import write_log


def start_agent():

    init_database()

    print("=" * 50)
    print("🚀 AzrioTrade AI запускается")
    print("=" * 50)

    print(f"Версия Python: {sys.version.split()[0]}")
    print(f"Время запуска: {datetime.datetime.now()}")

    print("\n✅ Все системы подключены")

    print("\n📊 Анализ рынка")
    print("-" * 40)

    analysis = get_signal("BTC/USDT")

    price = analysis["price"]
    ema = analysis["ema"]
    rsi = analysis["rsi"]
    signal = analysis["signal"]

    print(f"Цена BTC: {price}")
    print(f"EMA: {ema}")
    print(f"RSI: {rsi}")
    print(f"Сигнал: {signal}")


    print("\n🤖 Оценка AI")
    print("-" * 40)

    confidence = calculate_confidence(
        price,
        ema,
        rsi,
        signal
    )

    confidence_value = confidence["confidence"]

    print(f"Score согласования: {confidence_value}/100 (не вероятность выигрыша)")

    for reason in confidence["reasons"]:
        print(reason)


    print("\n🧠 Финальное решение")
    print("-" * 40)

    decision = make_decision(
        signal,
        confidence_value,
        risk_ok=True
    )

    print(f"Решение: {decision['decision']}")

    for reason in decision["reason"]:
        print(reason)


    print("\n🛡 Управление риском")
    print("-" * 40)

    risk = calculate_risk(
        balance=1000,
        risk_percent=1,
        entry_price=price
    )

    print(f"Баланс: {risk['balance']} USDT")
    print(f"Риск: {risk['risk_amount']} USDT")
    print(f"Стоп-лосс: {risk['stop_loss']}")
    print(f"Размер позиции: {risk['position_size']} BTC")


    # Сохраняем в базу
    save_analysis(
        price,
        ema,
        rsi,
        signal
    )


    # Полный AI журнал
    write_log(
        price,
        ema,
        rsi,
        signal,
        confidence_value,
        decision["decision"],
        risk["position_size"]
    )


    print("\n💾 Анализ сохранён")
    print("📝 AI решение записано в лог")
    print("🤖 AzrioTrade AI работает")


if __name__ == "__main__":

    start_agent()