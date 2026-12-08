"""Fail-closed monitor. Existing paper positions remain supervised after STOP."""
import time,datetime
from core.strategy import get_signal
from core.market_context import get_market_context
from core.database import init_database,save_analysis
from core.risk import calculate_risk
from core.confidence import calculate_confidence
from core.decision import make_decision
from core.logger import write_log
from core.paper_trader import open_trade,check_trade,update_position,get_open_trade
from core.exchange import get_price
def start_monitor(interval=60,stop_event=None):
    init_database()
    print("AzrioTrade PAPER monitor started",flush=True)
    while True:
        has_position=get_open_trade() is not None
        if stop_event and stop_event.is_set() and not has_position:
            print("Monitor stopped; no open position",flush=True); break
        try:
            # Price/position supervision is independent from whether every analysis feed is available.
            price=get_price("BTC/USDT")
            if not price or price<=0: raise ValueError("Invalid live price")
            closed=check_trade(price)
            position=update_position(price)
            if stop_event and stop_event.is_set():
                print("STOP: entries disabled; supervising existing position",flush=True)
                if closed or not get_open_trade(): break
                time.sleep(max(5,int(interval))); continue
            analysis=get_signal("BTC/USDT")
            context=get_market_context("BTC/USDT")
            signal=analysis.get("signal","WAIT")
            confidence=calculate_confidence(analysis.get("price",price),analysis.get("ema",0),
                                            analysis.get("rsi",50),signal,analysis.get("timeframes"))
            decision=make_decision(signal,confidence["score"],risk_ok=True,
                                   context_ready=context.get("entry_ready",False),
                                   data_complete=analysis.get("data_complete",False),
                                   position_open=position is not None)
            action=decision["decision"]
            risk=None
            if action in ("ENTER_LONG","ENTER_SHORT"):
                risk=calculate_risk(balance=1000,risk_percent=1,entry_price=price,
                                    stop_loss_percent=1.5,reward_ratio=2,
                                    side="LONG" if action=="ENTER_LONG" else "SHORT")
                open_trade(risk["side"],price,risk["stop_loss"],risk["take_profit"],
                           quantity=risk["position_size"])
            if analysis.get("data_complete"):
                save_analysis(analysis["price"],analysis["ema"],analysis["rsi"],signal)
            write_log(price,analysis.get("ema",0),analysis.get("rsi",0),signal,
                      confidence["score"],action,risk["position_size"] if risk else 0)
            print({"time":datetime.datetime.now(datetime.timezone.utc).isoformat(),
                   "price":price,"signal":signal,"score":confidence["score"],
                   "decision":action,"missing_sources":context.get("missing_sources",[])},flush=True)
            time.sleep(max(5,int(interval)))
        except Exception as error:
            print("Monitor error:",error,flush=True)
            time.sleep(10)
