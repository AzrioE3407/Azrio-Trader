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
