import unittest
from core.risk import calculate_risk
from core.decision import make_decision
from core.confidence import calculate_confidence
from core.strategy import _analyze_frame
class SafetyTests(unittest.TestCase):
    def test_risk_is_capped_to_one_percent(self):
        r=calculate_risk(balance=1000,risk_percent=1,entry_price=50000,stop_loss_percent=1.5)
        self.assertLessEqual(r["max_loss_before_fees"],10.000001)
        self.assertLessEqual(r["position_value"],1000)
    def test_risk_rejects_over_one_percent(self):
        with self.assertRaises(ValueError): calculate_risk(balance=1000,risk_percent=2,entry_price=50000)
    def test_missing_context_always_waits(self):
        d=make_decision("BUY",100,context_ready=False,data_complete=True)
        self.assertEqual(d["decision"],"WAIT")
    def test_incomplete_market_data_waits(self):
        d=make_decision("BUY",100,context_ready=True,data_complete=False)
        self.assertEqual(d["decision"],"WAIT")
    def test_score_is_not_probability(self):
        c=calculate_confidence(101,100,55,"BUY",{"1h":{"trend":"BULL"}})
        self.assertFalse(c["is_probability"])
    def test_position_blocks_new_entry(self):
        d=make_decision("BUY",99,context_ready=True,position_open=True)
        self.assertEqual(d["decision"],"MANAGE_POSITION")
    def test_stop_and_target_are_side_aware(self):
        long=calculate_risk(entry_price=100,side="LONG")
        short=calculate_risk(entry_price=100,side="SHORT")
        self.assertLess(long["stop_loss"],100); self.assertGreater(short["stop_loss"],100)
if __name__=="__main__": unittest.main()


class PaperTraderColumnTests(unittest.TestCase):
    def _open_trade_row(self):
        # Match the persisted SQLite column order, including quantity at index 10
        # and fees at index 11.
        return (
            1, "LONG", 100.0, 110.0, 98.5, 103.0, 19.58,
            "OPEN", "2026-01-01T00:00:00+00:00", None,
            2.0, 0.42, None, 19.58, "BTC/USDT",
        )

    def test_close_trade_uses_quantity_not_fees_column(self):
        from unittest.mock import patch
        from core import paper_trader

        with patch.object(paper_trader, "get_open_trade", return_value=self._open_trade_row()), \
             patch.object(paper_trader, "close_paper_trade") as close:
            result = paper_trader.close_trade(110.0, "TEST")
        self.assertEqual(result["quantity"], 2.0)
        self.assertAlmostEqual(result["profit"], 19.58, places=2)
        close.assert_called_once()
        self.assertAlmostEqual(close.call_args.args[0], 19.58, places=2)

    def test_status_reads_quantity_and_persisted_stops(self):
        from unittest.mock import patch
        from core import paper_trader

        with patch.object(paper_trader, "get_open_trade", return_value=self._open_trade_row()), \
             patch.object(paper_trader, "get_recent_trades", return_value=[]):
            status = paper_trader.get_status()
        position = status["position"]
        self.assertEqual(position["quantity"], 2.0)
        self.assertEqual(position["stop_loss"], 98.5)
        self.assertEqual(position["take_profit"], 103.0)


