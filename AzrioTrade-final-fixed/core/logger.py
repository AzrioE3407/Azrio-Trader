# AzrioTrade AI
# Расширенный журнал решений


import os
import datetime


LOG_FILE = "logs/azriotrade.log"


def init_logger():

    os.makedirs("logs", exist_ok=True)

    if not os.path.exists(LOG_FILE):

        with open(LOG_FILE, "w", encoding="utf-8") as file:
            file.write("AzrioTrade AI Decision Log\n")
            file.write("=" * 60 + "\n")


def write_log(
        price,
        ema,
        rsi,
        signal,
        confidence,
        decision,
        position_size
):

    init_logger()

    now = datetime.datetime.now()

    message = (
        f"{now} | "
        f"BTC:{price} | "
        f"EMA:{ema} | "
        f"RSI:{rsi} | "
        f"SIGNAL:{signal} | "
        f"CONFLUENCE_SCORE:{confidence}/100 | "
        f"ACTION:{decision} | "
        f"SIZE:{position_size} BTC\n"
    )

    with open(LOG_FILE, "a", encoding="utf-8") as file:
        file.write(message)


if __name__ == "__main__":

    write_log(
        47474.85,
        47339.62,
        54.29,
        "BUY",
        100,
        "ENTER_LONG",
        0.010532
    )

    print("📝 Advanced AI log created")