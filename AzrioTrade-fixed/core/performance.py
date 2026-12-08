# AzrioTrade AI
# Анализ эффективности решений


from core.database import init_database, get_history



def analyze_performance():

    init_database()

    history = get_history()


    print("=" * 50)
    print("📈 AzrioTrade Performance Analyzer")
    print("=" * 50)


    if not history:

        print("Нет данных для анализа")
        return



    total = len(history)

    buy_count = 0
    sell_count = 0


    for row in history:

        signal = row[5]

        if signal == "BUY":
            buy_count += 1

        elif signal == "SELL":
            sell_count += 1



    print(f"\nВсего анализов: {total}")

    print(f"BUY сигналов: {buy_count}")

    print(f"SELL сигналов: {sell_count}")


    print("\nПоследний сигнал:")

    last = history[0]

    print(
        f"{last[1]} | "
        f"BTC:{last[2]} | "
        f"{last[5]}"
    )


    print("\nСтатус стратегии:")


    if buy_count > sell_count:

        print("🟢 Активный восходящий режим")

    elif sell_count > buy_count:

        print("🔴 Активный нисходящий режим")

    else:

        print("🟡 Нейтральный режим")



if __name__ == "__main__":

    analyze_performance()