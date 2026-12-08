import unittest
from unittest.mock import patch
from core.risk import calculate_risk
from core.decision import make_decision
from core.confidence import calculate_confidence

class SafetyTests(unittest.TestCase):
    def test_risk_is_capped_to_one_percent(self):
        r=calculate_risk(balance=1000,risk_percent=1,entry_price=50000,stop_loss_percent=1.5)
        self.assertLessEqual(r["max_loss_before_fees"],10.000001); self.assertLessEqual(r["position_value"],1000)
    def test_risk_rejects_over_one_percent(self):
        with self.assertRaises(ValueError): calculate_risk(balance=1000,risk_percent=2,entry_price=50000)
    def test_missing_context_always_waits(self):
        self.assertEqual(make_decision("BUY",100,context_ready=False,data_complete=True)["decision"],"WAIT")
    def test_incomplete_market_data_waits(self):
        self.assertEqual(make_decision("BUY",100,context_ready=True,data_complete=False)["decision"],"WAIT")
    def test_score_is_not_probability(self):
        self.assertFalse(calculate_confidence(101,100,55,"BUY",{"1h":{"trend":"BULL"}})["is_probability"])
    def test_position_blocks_new_entry(self):
        self.assertEqual(make_decision("BUY",99,context_ready=True,position_open=True)["decision"],"MANAGE_POSITION")
    def test_stop_and_target_are_side_aware(self):
        self.assertLess(calculate_risk(entry_price=100,side="LONG")["stop_loss"],100)
        self.assertGreater(calculate_risk(entry_price=100,side="SHORT")["stop_loss"],100)

class PaperTraderGuardTests(unittest.TestCase):
    def row(self,qty=2.0):
        return (7,"LONG",100.0,101.0,98.0,104.0,1.8,"OPEN","2026-01-01",None,qty,0.2,None,1.8,"BTC/USDT")
    def test_open_rejects_invalid_quantities(self):
        from core import paper_trader
        with patch.object(paper_trader,"get_open_trade",return_value=None), patch.object(paper_trader,"save_paper_trade") as save:
            for q in (0,-1,float("nan"),float("inf")): self.assertFalse(paper_trader.open_trade("LONG",100,98,104,q))
            save.assert_not_called()
    def test_legacy_zero_quantity_hides_pnl_and_flags_error(self):
        from core import paper_trader
        with patch.object(paper_trader,"get_open_trade",return_value=self.row(0)), patch.object(paper_trader,"get_recent_trades",return_value=[]):
            p=paper_trader.get_status()["position"]
        self.assertTrue(p["integrity_error"]); self.assertIsNone(p["floating_profit"])
    def test_zero_quantity_cannot_update_or_close(self):
        from core import paper_trader
        with patch.object(paper_trader,"get_open_trade",return_value=self.row(0)), patch.object(paper_trader,"update_paper_trade") as u, patch.object(paper_trader,"close_paper_trade") as c:
            self.assertIsNone(paper_trader.update_position(102)); self.assertIsNone(paper_trader.close_trade(102,"TEST"))
        u.assert_not_called(); c.assert_not_called()
    def test_valid_close_uses_quantity_and_trade_id(self):
        from core import paper_trader
        with patch.object(paper_trader,"get_open_trade",return_value=self.row()), patch.object(paper_trader,"close_paper_trade",return_value=True) as c:
            result=paper_trader.close_trade(110,"TEST")
        self.assertEqual(result["quantity"],2.0); self.assertAlmostEqual(result["profit"],19.58,places=2)
        c.assert_called_once_with(7,19.58,"TEST",0.42)
    def test_update_targets_only_current_trade_id(self):
        from core import paper_trader
        with patch.object(paper_trader,"get_open_trade",return_value=self.row()), patch.object(paper_trader,"update_paper_trade",return_value=True) as u:
            result=paper_trader.update_position(110)
        self.assertEqual(result["quantity"],2.0); self.assertEqual(u.call_args.args[0],7)


class PaperDatabasePersistenceTests(unittest.TestCase):
    def test_database_rejects_zero_quantity_and_duplicate_open_trade(self):
        import tempfile
        from pathlib import Path
        from core import database
        with tempfile.TemporaryDirectory() as folder, patch.object(database,"DB_NAME",Path(folder)/"test.db"):
            database.init_database()
            with self.assertRaises(ValueError):
                database.save_paper_trade("LONG",100,98,104,0,0.1)
            first=database.save_paper_trade("LONG",100,98,104,0.5,0.05)
            self.assertGreater(first,0)
            with self.assertRaises(RuntimeError):
                database.save_paper_trade("SHORT",100,102,96,0.5,0.05)

    def test_database_updates_and_closes_only_matching_valid_trade(self):
        import tempfile
        from pathlib import Path
        from core import database
        with tempfile.TemporaryDirectory() as folder, patch.object(database,"DB_NAME",Path(folder)/"test.db"):
            database.init_database()
            trade_id=database.save_paper_trade("LONG",100,98,104,0.5,0.05)
            self.assertTrue(database.update_paper_trade(trade_id,101,0.4))
            self.assertTrue(database.close_paper_trade(trade_id,0.4,"TEST",0.1))
            self.assertIsNone(database.get_open_trade())

    def test_legacy_schema_is_migrated_before_status_and_invalid_row_blocks_start(self):
        import sqlite3, tempfile
        from pathlib import Path
        from core import database, web_controller
        with tempfile.TemporaryDirectory() as folder, patch.object(database,"DB_NAME",Path(folder)/"legacy.db"):
            conn=sqlite3.connect(database.DB_NAME)
            conn.execute("""CREATE TABLE paper_trades(
                id INTEGER PRIMARY KEY AUTOINCREMENT,side TEXT,entry REAL,current_price REAL,
                stop_loss REAL,take_profit REAL,profit REAL DEFAULT 0,status TEXT,
                open_time TEXT,close_time TEXT)""")
            conn.execute("""INSERT INTO paper_trades(
                side,entry,current_price,stop_loss,take_profit,profit,status,open_time)
                VALUES('LONG',100,101,98,104,0,'OPEN','2026-01-01')""")
            conn.commit(); conn.close()
            status=web_controller.get_status()
            self.assertTrue(status["position_integrity_error"])
            self.assertTrue(status["paper_trading"]["position"]["integrity_error"])
            self.assertEqual(status["paper_trading"]["position"]["quantity"],0)
            self.assertFalse(web_controller.start_bot())
            check=sqlite3.connect(database.DB_NAME)
            try:
                columns={row[1] for row in check.execute("PRAGMA table_info(paper_trades)")}
            finally:
                check.close()
            self.assertIn("quantity",columns)
            self.assertIn("fees",columns)


if __name__=="__main__": unittest.main()
