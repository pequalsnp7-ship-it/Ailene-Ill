import unittest
from ailene_iv.engine import Quote, analyze_pair, RiskGate, PaperBroker

class EngineTests(unittest.TestCase):
    def setUp(self):
        self.a=Quote("A",99.9,100.0,5); self.b=Quote("B",100.5,100.6,5)
    def test_spread_direction(self):
        o=analyze_pair(self.a,self.b,2)
        self.assertEqual((o.buy_venue,o.sell_venue),("A","B"))
        self.assertAlmostEqual(o.net_edge_bps,38.0)
    def test_kill_switch(self):
        self.assertFalse(RiskGate(kill_switch=True).evaluate(10,100).approved)
    def test_daily_limit(self):
        g=RiskGate(50,60,10,False); self.assertTrue(g.evaluate(40,20).approved)
        g.record(40); self.assertFalse(g.evaluate(30,20).approved)
    def test_paper_fill_only(self):
        f=PaperBroker().submit(analyze_pair(self.a,self.b),20)
        self.assertEqual(f["execution"],"PAPER_ONLY")

if __name__=="__main__": unittest.main()
