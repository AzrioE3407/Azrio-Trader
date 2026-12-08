"""Canonical entry point: launch the local PAPER dashboard."""
from web_dashboard import app

if __name__ == "__main__":
    print("AzrioTrade PAPER dashboard: http://127.0.0.1:5000", flush=True)
    print("No live orders are enabled. Start the PAPER monitor from the dashboard only.", flush=True)
    app.run(host="127.0.0.1", port=5000)
