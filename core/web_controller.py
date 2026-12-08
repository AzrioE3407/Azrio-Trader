"""Thread-safe monitor lifecycle; stopping pauses new scans but does not close positions."""
import threading
from core.monitor import start_monitor
from core.paper_trader import get_status as get_paper_status
_lock=threading.RLock()
_stop_event=threading.Event()
_bot_thread=None
def _run():
    try: start_monitor(interval=60,stop_event=_stop_event)
    finally:
        with _lock: _stop_event.set()
def start_bot():
    global _bot_thread
    with _lock:
        if _bot_thread and _bot_thread.is_alive(): return False
        _stop_event.clear()
        _bot_thread=threading.Thread(target=_run,name="AzrioTradeMonitor",daemon=True)
        _bot_thread.start()
        return True
def stop_bot():
    _stop_event.set()
    return True
def get_status():
    with _lock: running=bool(_bot_thread and _bot_thread.is_alive() and not _stop_event.is_set())
    return {"running":running,"paper_trading":get_paper_status(),"mode":"PAPER_ONLY"}
