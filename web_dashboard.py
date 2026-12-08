from flask import Flask, render_template, jsonify

from core.database import init_database, get_history

from core.confidence import calculate_confidence
from core.decision import make_decision
from core.risk import calculate_risk

from core.web_controller import (
    start_bot,
    stop_bot,
    get_status
)


app = Flask(__name__)





@app.route("/")
def index():


    init_database()


    history = get_history()



    if history:

        last = history[0]

        price = last[2]

        ema = last[3]

        rsi = last[4]

        signal = last[5]


    else:

        price = 0

        ema = 0

        rsi = 0

        signal = "WAIT"






    confidence = calculate_confidence(

        price,

        ema,

        rsi,

        signal

    )





    decision = make_decision(

        signal,

        confidence["confidence"],

        True

    )


    action = decision["decision"]





    if "LONG" in action:

        css = "buy"

    elif "SHORT" in action:

        css = "sell"

    else:

        css = "wait"







    if price > 0:


        risk = calculate_risk(

            balance=1000,

            risk_percent=1,

            entry_price=price

        )


    else:


        risk = {

            "position_size": 0,

            "stop_loss": 0

        }







    paper = get_status()["paper_trading"]



    paper_balance = paper["balance"]

    paper_position = paper["position"]

    paper_trades = paper.get("trades", [])





    print(

        "DASHBOARD DATA:",

        price,

        ema,

        rsi,

        signal,

        flush=True

    )






    return render_template(

        "terminal.html",

        price=price,

        ema=ema,

        rsi=rsi,

        signal=signal,

        confidence=confidence["confidence"],

        decision=action,

        decision_class=css,

        position=risk["position_size"],

        stop=risk["stop_loss"],

        total=len(history),

        mode=("PAPER MONITOR RUNNING" if get_status()["running"] else "PAPER MONITOR STOPPED"),

        history=history,

        paper_balance=paper_balance,

        paper_position=paper_position,

        paper_trades=paper_trades

    )








@app.route("/start", methods=["POST"])
def start():


    start_bot()


    return jsonify({

        "message":"AI STARTED"

    })







@app.route("/stop", methods=["POST"])
def stop():


    stop_bot()


    return jsonify({

        "message":"AI STOPPED"

    })







@app.route("/status")
def status():


    return jsonify(

        get_status()

    )







if __name__ == "__main__":


    print(

        "🚀 AzrioTrade Web Dashboard started",

        flush=True

    )


    app.run(

        host="127.0.0.1",

        port=5000

    )