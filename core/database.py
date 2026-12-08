# AzrioTrade AI
# Database Manager


import sqlite3
import datetime



DB_NAME = "azriotrade.db"






def get_connection():

    return sqlite3.connect(DB_NAME)







def init_database():


    conn = get_connection()

    cursor = conn.cursor()



    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS market_history
        (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            time TEXT,
            price REAL,
            ema REAL,
            rsi REAL,
            signal TEXT
        )
        """
    )



    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS paper_trades
        (
            id INTEGER PRIMARY KEY AUTOINCREMENT,

            side TEXT,

            entry REAL,

            current_price REAL,

            stop_loss REAL,

            take_profit REAL,

            profit REAL DEFAULT 0,

            status TEXT,

            open_time TEXT,

            close_time TEXT

        )
        """
    )



    conn.commit()

    conn.close()








def save_analysis(price, ema, rsi, signal):


    conn = get_connection()

    cursor = conn.cursor()



    cursor.execute(

        """
        INSERT INTO market_history
        (
            time,
            price,
            ema,
            rsi,
            signal
        )

        VALUES (?, ?, ?, ?, ?)

        """,

        (

            str(datetime.datetime.now()),

            float(price),

            float(ema),

            float(rsi),

            signal

        )

    )


    conn.commit()

    conn.close()







def get_history():


    conn = get_connection()

    cursor = conn.cursor()



    cursor.execute(

        """
        SELECT *
        FROM market_history
        ORDER BY id DESC
        """

    )


    data = cursor.fetchall()


    conn.close()



    return data







# =========================
# PAPER TRADING DATABASE
# =========================






def save_paper_trade(

        side,

        entry,

        stop_loss,

        take_profit

):


    conn = get_connection()

    cursor = conn.cursor()



    cursor.execute(

        """
        INSERT INTO paper_trades
        (
            side,
            entry,
            current_price,
            stop_loss,
            take_profit,
            status,
            open_time
        )

        VALUES (?, ?, ?, ?, ?, ?, ?)

        """,

        (

            side,

            float(entry),

            float(entry),

            float(stop_loss),

            float(take_profit),

            "OPEN",

            str(datetime.datetime.now())

        )

    )



    conn.commit()

    conn.close()







def update_paper_trade(

        current_price,

        profit

):


    conn = get_connection()

    cursor = conn.cursor()



    cursor.execute(

        """
        UPDATE paper_trades

        SET

        current_price = ?,

        profit = ?

        WHERE status = 'OPEN'

        """,

        (

            float(current_price),

            float(profit)

        )

    )



    conn.commit()

    conn.close()







def close_paper_trade(

        profit

):


    conn = get_connection()

    cursor = conn.cursor()



    cursor.execute(

        """
        UPDATE paper_trades

        SET

        profit = ?,

        status = 'CLOSED',

        close_time = ?

        WHERE status = 'OPEN'

        """,

        (

            float(profit),

            str(datetime.datetime.now())

        )

    )



    conn.commit()

    conn.close()







def get_open_trade():


    conn = get_connection()

    cursor = conn.cursor()



    cursor.execute(

        """
        SELECT *

        FROM paper_trades

        WHERE status='OPEN'

        ORDER BY id DESC

        LIMIT 1

        """

    )



    trade = cursor.fetchone()



    conn.close()



    return trade