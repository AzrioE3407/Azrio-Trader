"""External market context; absent critical providers are never fabricated."""
import time
import ccxt
def get_market_context(symbol="BTC/USDT"):
    result={"orderbook":None,"funding_rate":None,"open_interest":None,
            "liquidation_heatmap":None,"news":None,"economic_calendar":None,
            "checked_at":int(time.time()),"errors":{}}
    try:
        ex=ccxt.binance({"enableRateLimit":True,"timeout":12000})
        book=ex.fetch_order_book(symbol,limit=20); bids=book.get("bids") or []; asks=book.get("asks") or []
        if bids and asks:
            bv=sum(float(p)*float(q) for p,q in bids); av=sum(float(p)*float(q) for p,q in asks)
            result["orderbook"]={"best_bid":bids[0][0],"best_ask":asks[0][0],
                                 "imbalance":(bv-av)/max(bv+av,1e-12)}
    except Exception as exc: result["errors"]["orderbook"]=f"{type(exc).__name__}: {exc}"
    try:
        ex=ccxt.binanceusdm({"enableRateLimit":True,"timeout":12000})
        result["funding_rate"]=ex.fetch_funding_rate(symbol).get("fundingRate")
        oi=ex.fetch_open_interest(symbol)
        result["open_interest"]=oi.get("openInterestAmount") or oi.get("openInterestValue")
    except Exception as exc: result["errors"]["derivatives"]=f"{type(exc).__name__}: {exc}"
    required=("orderbook","funding_rate","open_interest","liquidation_heatmap","news","economic_calendar")
    result["missing_sources"]=[name for name in required if result[name] is None]
    result["entry_ready"]=not result["missing_sources"]
    return result
