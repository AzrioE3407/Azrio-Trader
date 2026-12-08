"""Single-position paper execution with strict quantity and integrity guards."""
import datetime, math
from core.database import save_paper_trade,update_paper_trade,close_paper_trade,get_open_trade,get_recent_trades
FEE_RATE=0.001
balance=1000.0

def _pnl(side,entry,price,qty):
    if side not in ("LONG","SHORT") or not all(math.isfinite(float(v)) for v in (entry,price,qty)) or float(entry)<=0 or float(price)<=0 or float(qty)<=0:
        raise ValueError("Cannot calculate PnL for an invalid paper position")
    raw=(price-entry)*qty if side=="LONG" else (entry-price)*qty
    fees=(entry+price)*qty*FEE_RATE
    return raw-fees,fees

def _valid_open_trade(trade):
    if not trade: return False
    try:
        side,entry,qty=trade[1],float(trade[2]),float(trade[10] or 0)
        return side in ("LONG","SHORT") and math.isfinite(entry) and math.isfinite(qty) and entry>0 and qty>0
    except (IndexError,TypeError,ValueError): return False

def open_trade(side,price,stop_loss,take_profit,quantity=0.0,symbol="BTC/USDT"):
    if get_open_trade(): return False
    try:
        price,quantity,stop_loss,take_profit=map(float,(price,quantity,stop_loss,take_profit))
        vals=(price,quantity,stop_loss,take_profit)
        if side not in ("LONG","SHORT") or not all(math.isfinite(v) for v in vals) or min(vals)<=0: return False
        if (side=="LONG" and not stop_loss<price<take_profit) or (side=="SHORT" and not take_profit<price<stop_loss): return False
    except (TypeError,ValueError): return False
    save_paper_trade(side,price,stop_loss,take_profit,quantity,price*quantity*FEE_RATE,symbol)
    return True

def update_position(price):
    trade=get_open_trade()
    if not trade or not _valid_open_trade(trade): return None
    side,entry,trade_id=trade[1],float(trade[2]),int(trade[0]); qty=float(trade[10])
    try: pnl,fees=_pnl(side,entry,float(price),qty)
    except (TypeError,ValueError): return None
    if not update_paper_trade(trade_id,price,pnl,peak_profit=pnl,fees=fees): return None
    return {"side":side,"entry":entry,"current_price":float(price),"quantity":qty,"floating_profit":round(pnl,4)}

def close_trade(price,reason):
    trade=get_open_trade()
    if not trade or not _valid_open_trade(trade): return None
    side,entry,trade_id=trade[1],float(trade[2]),int(trade[0]); qty=float(trade[10])
    try: pnl,fees=_pnl(side,entry,float(price),qty)
    except (TypeError,ValueError): return None
    if not close_paper_trade(trade_id,pnl,reason,fees): return None
    return {"side":side,"entry":entry,"exit":float(price),"quantity":qty,"profit":round(pnl,4),
            "reason":reason,"time":datetime.datetime.now(datetime.timezone.utc).isoformat()}

def check_trade(price):
    trade=get_open_trade()
    if not trade or not _valid_open_trade(trade): return None
    side,stop,target=trade[1],float(trade[4]),float(trade[5]); price=float(price)
    if side=="LONG":
        if price<=stop: return close_trade(price,"STOP LOSS")
        if price>=target: return close_trade(price,"TAKE PROFIT")
    else:
        if price>=stop: return close_trade(price,"STOP LOSS")
        if price<=target: return close_trade(price,"TAKE PROFIT")
    return None

def get_status():
    trade=get_open_trade(); position=None
    if trade:
        valid=_valid_open_trade(trade)
        position={"side":trade[1],"entry":float(trade[2]),"current_price":float(trade[3]),
            "stop_loss":float(trade[4]),"take_profit":float(trade[5]),
            "profit":float(trade[6]),"floating_profit":float(trade[6]),
            "quantity":float(trade[10] or 0),"integrity_error":not valid}
        if not valid: position["profit"]=None; position["floating_profit"]=None
    return {"balance":balance,"position":position,"trades":get_recent_trades(100)}
