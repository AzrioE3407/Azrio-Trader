# AzrioTrade AI
# Полная панель состояния


from core.database import init_database, get_history
from core.confidence import calculate_confidence
from core.decision import make_decision
from core.risk import calculate_risk



def show_dashboard():

    init_database()

    history = get_history()


    print("=" * 60)
    print("🚀 AzrioTrade AI Dashboard")
    print("=" * 60)


    if not history:

        print("Нет данных")
        return



    last = history[0]


    price = last[2]
    ema = last[3]
    rsi = last[4]
    signal = last[5]


    print("\n📊 Market")
    print("-" * 40)

    print(f"BTC/USDT: {price}")
    print(f"EMA: {ema}")
    print(f"RSI: {rsi}")
    print(f"Signal: {signal}")



    confidence = calculate_confidence(
        price,
        ema,
        rsi,
        signal
    )


    print("\n🤖 AI Analysis")
    print("-" * 40)

    print(
        f"Confidence: {confidence['confidence']}%"
    )


    decision = make_decision(
        signal,
        confidence["confidence"],
        risk_ok=True
    )


    print(
        f"Decision: {decision['decision']}"
    )


    risk = calculate_risk(
        balance=1000,
        risk_percent=1,
        entry_price=price
    )


    print("\n🛡 Risk Manager")
    print("-" * 40)

    print(
        f"Position: {risk['position_size']} BTC"
    )

    print(
        f"Stop-loss: {risk['stop_loss']}"
    )



    print("\n📈 Performance")
    print("-" * 40)

    print(
        f"Total analyses: {len(history)}"
    )


    buy = 0

    for row in history:

        if row[5] == "BUY":
            buy += 1


    if buy > len(history) / 2:

        print("Mode: 🟢 Bullish")

    else:

        print("Mode: 🟡 Neutral")



    print("\n📜 Last decisions")
    print("-" * 40)


    for row in history[:5]:

        print(
            f"{row[1]} | "
            f"BTC:{row[2]} | "
            f"{row[5]}"
        )



if __name__ == "__main__":

    show_dashboard()