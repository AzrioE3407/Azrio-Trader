# AzrioTrade AI
# Live Monitor + Paper Trading + P/L Tracking


import time
import datetime


from core.strategy import get_signal
from core.database import init_database, save_analysis

from core.risk import calculate_risk
from core.confidence import calculate_confidence
from core.decision import make_decision
from core.logger import write_log


from core.paper_trader import (
    open_trade,
    check_trade,
    update_position
)






def start_monitor(interval=60, status_check=None):


    init_database()



    print("=" * 50)

    print(
        "👁 AzrioTrade AI Live Monitor запущен"
    )

    print("=" * 50)





    while True:


        if status_check and not status_check():


            print(
                "⏸ Монитор остановлен",
                flush=True
            )


            break





        try:



            analysis = get_signal(
                "BTC/USDT"
            )


            price = analysis["price"]

            ema = analysis["ema"]

            rsi = analysis["rsi"]

            signal = analysis["signal"]





            print("\n" + "-" * 50)


            print(
                f"⏰ {datetime.datetime.now()}"
            )


            print("\n📊 Рынок")

            print(
                f"BTC/USDT: {price}"
            )

            print(
                f"EMA: {ema}"
            )

            print(
                f"RSI: {rsi}"
            )

            print(
                f"Сигнал: {signal}"
            )






            # Обновляем открытую позицию

            position = update_position(price)


            if position:


                print("\n💰 PAPER POSITION")

                print(
                    "Side:",
                    position["side"]
                )

                print(
                    "Entry:",
                    position["entry"]
                )

                print(
                    "Current:",
                    position["current_price"]
                )

                print(
                    "Floating P/L:",
                    position["floating_profit"]
                )






            confidence = calculate_confidence(

                price,

                ema,

                rsi,

                signal

            )


            confidence_value = confidence["confidence"]





            decision = make_decision(

                signal,

                confidence_value,

                risk_ok=True

            )


            action = decision["decision"]





            print("\n🧠 Решение AI")

            print(
                f"Действие: {action}"
            )






            risk = calculate_risk(

                balance=1000,

                risk_percent=1,

                entry_price=price

            )






            closed = check_trade(price)


            if closed:


                print(

                    "💰 Сделка закрыта:",

                    closed

                )






            if action == "ENTER_LONG":


                stop_loss = price * 0.98

                take_profit = price * 1.04



                open_trade(

                    "LONG",

                    price,

                    stop_loss,

                    take_profit

                )





            elif action == "ENTER_SHORT":


                stop_loss = price * 1.02

                take_profit = price * 0.96



                open_trade(

                    "SHORT",

                    price,

                    stop_loss,

                    take_profit

                )







            save_analysis(

                price,

                ema,

                rsi,

                signal

            )





            write_log(

                price,

                ema,

                rsi,

                signal,

                confidence_value,

                action,

                risk["position_size"]

            )





            print("\n💾 Данные сохранены")

            print(
                f"⏳ Следующая проверка через {interval} секунд"
            )



            time.sleep(interval)





        except Exception as error:


            print(

                "❌ Ошибка:",

                error

            )


            time.sleep(10)