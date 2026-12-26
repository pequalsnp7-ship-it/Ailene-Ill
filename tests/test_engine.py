import unittest
from ailene_iv.engine import Quote,analyze_pair,RiskGate,PaperBroker
from ailene_iv.adapters import require_live_execution,LiveExecutionUnavailable

class Tests(unittest.TestCase):
    def setUp(self): self.a=Quote("A",99.9,100,5); self.b=Quote("B",100.5,100.6,5)
    def test_spread_direction_and_fees(self):
        x=analyze_pair(self.a,self.b,2); self.assertEqual(x.buy_venue,"A"); self.assertEqual(x.sell_venue,"B")
        self.assertAlmostEqual(x.net_edge_bps,48.0)
    def test_kill_switch(self): self.assertFalse(RiskGate(kill_switch=True).evaluate(10,100).approved)
    def test_daily_cap(self):
        g=RiskGate(50,60,10,False); self.assertTrue(g.evaluate(40,20).approved); g.record(40)
        self.assertFalse(g.evaluate(30,20).approved)
    def test_paper_fill(self):
        f=PaperBroker().submit(analyze_pair(self.a,self.b),20); self.assertEqual(f["execution"],"PAPER_ONLY")
    def test_live_not_implemented(self):
        with self.assertRaises(LiveExecutionUnavailable): require_live_execution()

if __name__=="__main__": unittest.main()
