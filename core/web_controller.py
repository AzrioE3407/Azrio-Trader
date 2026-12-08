"""Thread-safe monitor lifecycle; invalid persisted positions block startup."""
import threading
from core.database import init_database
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
    # API callers may hit /start before visiting the dashboard. Always migrate
    # an older SQLite schema before reading tuple fields such as quantity.
    init_database()
    paper=get_paper_status()
    position=paper.get("position")
    if position and position.get("integrity_error"):
        return False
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
    # /status and /start must be safe even when called before GET /.
    init_database()
    with _lock:
        alive=bool(_bot_thread and _bot_thread.is_alive())
        enabled=alive and not _stop_event.is_set()
    paper=get_paper_status()
    position=paper["position"]
    invalid=bool(position and position.get("integrity_error"))
    supervising=alive and _stop_event.is_set() and position is not None
    return {"running":enabled,"thread_alive":alive,"entries_enabled":enabled,
        "supervising_position":supervising,"position_integrity_error":invalid,
        "paper_trading":paper,"mode":"PAPER_ONLY"}
