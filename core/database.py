"""SQLite persistence with fail-closed paper position guards."""
import datetime, math, sqlite3
from contextlib import contextmanager
from pathlib import Path
DB_NAME = Path(__file__).resolve().parents[1] / "azriotrade.db"

def get_connection():
    conn=sqlite3.connect(str(DB_NAME),timeout=15)
    conn.row_factory=sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA busy_timeout=15000")
    return conn

@contextmanager
def _connection():
    conn=get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()

def _columns(conn,table):
    return {row["name"] for row in conn.execute(f"PRAGMA table_info({table})")}

def init_database():
    with _connection() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS market_history(
            id INTEGER PRIMARY KEY AUTOINCREMENT,time TEXT,price REAL,ema REAL,rsi REAL,signal TEXT)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS paper_trades(
            id INTEGER PRIMARY KEY AUTOINCREMENT,side TEXT,entry REAL,current_price REAL,
            stop_loss REAL,take_profit REAL,profit REAL DEFAULT 0,status TEXT,
            open_time TEXT,close_time TEXT)""")
        cols=_columns(conn,"paper_trades")
        additions={"quantity":"REAL NOT NULL DEFAULT 0","fees":"REAL NOT NULL DEFAULT 0",
                   "close_reason":"TEXT","peak_profit":"REAL NOT NULL DEFAULT 0",
                   "symbol":"TEXT DEFAULT 'BTC/USDT'"}
        for name,declaration in additions.items():
            if name not in cols:
                conn.execute(f"ALTER TABLE paper_trades ADD COLUMN {name} {declaration}")

def save_analysis(price,ema,rsi,signal):
    with _connection() as conn:
        conn.execute("INSERT INTO market_history(time,price,ema,rsi,signal) VALUES(?,?,?,?,?)",
            (datetime.datetime.now(datetime.timezone.utc).isoformat(),float(price),float(ema),float(rsi),str(signal)))

def get_history(limit=500):
    with _connection() as conn:
        return [tuple(r) for r in conn.execute("SELECT * FROM market_history ORDER BY id DESC LIMIT ?",(int(limit),))]

def save_paper_trade(side,entry,stop_loss,take_profit,quantity=0.0,fees=0.0,symbol="BTC/USDT"):
    values=tuple(float(v) for v in (entry,stop_loss,take_profit,quantity,fees))
    if side not in ("LONG","SHORT") or not all(math.isfinite(v) for v in values) or values[0]<=0 or values[3]<=0 or values[4]<0:
        raise ValueError("Invalid paper trade: entry and quantity must be positive finite values")
    with _connection() as conn:
        conn.execute("BEGIN IMMEDIATE")
        if conn.execute("SELECT 1 FROM paper_trades WHERE status='OPEN' LIMIT 1").fetchone():
            raise RuntimeError("An open paper trade already exists")
        cur=conn.execute("""INSERT INTO paper_trades(
            side,entry,current_price,stop_loss,take_profit,status,open_time,quantity,fees,symbol
            ) VALUES(?,?,?,?,?,'OPEN',?,?,?,?)""",
            (side,values[0],values[0],values[1],values[2],
             datetime.datetime.now(datetime.timezone.utc).isoformat(),values[3],values[4],symbol))
        return cur.lastrowid

def update_paper_trade(trade_id,current_price,profit,peak_profit=None,fees=None):
    with _connection() as conn:
        fields=["current_price=?","profit=?"]; values=[float(current_price),float(profit)]
        if peak_profit is not None:
            fields.append("peak_profit=MAX(peak_profit,?)"); values.append(float(peak_profit))
        if fees is not None:
            fields.append("fees=?"); values.append(float(fees))
        cur=conn.execute("UPDATE paper_trades SET "+",".join(fields)+
            " WHERE id=? AND status='OPEN' AND quantity>0",(*values,int(trade_id)))
        return cur.rowcount==1

def close_paper_trade(trade_id,profit,reason="MANUAL",fees=None):
    with _connection() as conn:
        fields=["profit=?","status='CLOSED'","close_time=?","close_reason=?"]
        values=[float(profit),datetime.datetime.now(datetime.timezone.utc).isoformat(),str(reason)]
        if fees is not None:
            fields.append("fees=?"); values.append(float(fees))
        cur=conn.execute("UPDATE paper_trades SET "+",".join(fields)+
            " WHERE id=? AND status='OPEN' AND quantity>0",(*values,int(trade_id)))
        return cur.rowcount==1

def get_open_trade():
    with _connection() as conn:
        row=conn.execute("SELECT * FROM paper_trades WHERE status='OPEN' ORDER BY id DESC LIMIT 1").fetchone()
        return tuple(row) if row else None

def get_recent_trades(limit=100):
    with _connection() as conn:
        return [dict(r) for r in conn.execute("SELECT * FROM paper_trades ORDER BY id DESC LIMIT ?",(int(limit),))]
