"""Read-only-capable dashboard backed by the persisted paper account."""
from flask import Flask, render_template, jsonify

from core.database import init_database, get_history
from core.confidence import calculate_confidence
from core.decision import make_decision
from core.risk import calculate_risk
from core.web_controller import start_bot, stop_bot, get_status

app = Flask(__name__)


@app.route("/")
def index():
    init_database()
    history = get_history()
    if history:
        last = history[0]
        price, ema, rsi, signal = last[2], last[3], last[4], last[5]
    else:
        price, ema, rsi, signal = 0, 0, 0, "WAIT"

    confidence = calculate_confidence(price, ema, rsi, signal)
    decision = make_decision(
        signal,
        confidence["score"],
        risk_ok=True,
        context_ready=False,
        data_complete=bool(history),
    )
    action = decision["decision"]
    decision_class = (
        "buy" if action == "ENTER_LONG"
        else "sell" if action == "ENTER_SHORT"
        else "wait"
    )

    status = get_status()
    paper = status["paper_trading"]
    paper_position = paper["position"]

    # Display the persisted position's actual stop and size, not a newly
    # calculated hypothetical stop based on the latest market price.
    if paper_position:
        position_size = paper_position["quantity"]
        stop = paper_position["stop_loss"]
        risk_label = "Open paper position"
    elif price > 0:
        risk = calculate_risk(
            balance=paper["balance"],
            risk_percent=1,
            entry_price=price,
        )
        position_size = risk["position_size"]
        stop = risk["stop_loss"]
        risk_label = "Estimated next position"
    else:
        position_size, stop = 0, 0
        risk_label = "No market data"

    mode = (
        "PAPER MONITOR RUNNING"
        if status["running"]
        else "SUPERVISING OPEN POSITION"
        if status["supervising_position"]
        else "PAPER MONITOR STOPPED"
    )

    return render_template(
        "terminal.html",
        price=price,
        ema=ema,
        rsi=rsi,
        signal=signal,
        confidence=confidence["score"],
        decision=action,
        decision_class=decision_class,
        position=position_size,
        position_label=risk_label,
        stop=stop,
        total=len(history),
        mode=mode,
        history=history,
        paper_balance=paper["balance"],
        paper_position=paper_position,
        paper_trades=paper["trades"],
    )


@app.route("/start", methods=["POST"])
def start():
    started = start_bot()
    return jsonify({"message": "AI STARTED" if started else "AI ALREADY RUNNING"})


@app.route("/stop", methods=["POST"])
def stop():
    stop_bot()
    return jsonify({"message": "AI STOP REQUESTED; OPEN PAPER POSITION REMAINS SUPERVISED"})


@app.route("/status")
def status():
    return jsonify(get_status())


if __name__ == "__main__":
    print("AzrioTrade Web Dashboard started", flush=True)
    app.run(host="127.0.0.1", port=5000)
