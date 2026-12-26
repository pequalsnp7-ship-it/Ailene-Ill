import math
import unittest
from ailene_iv.engine import Quote, analyze_pair, RiskGate, PaperBroker
from ailene_iv.security import valid_basic_auth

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
        g=RiskGate(50,60,10,False); self.assertTrue(g.approve_and_record(40,20).approved)
        self.assertFalse(g.approve_and_record(30,20).approved)
    def test_paper_fill_only(self):
        f=PaperBroker().submit(analyze_pair(self.a,self.b),20)
        self.assertEqual(f["execution"],"PAPER_ONLY")
    def test_nonfinite_order_rejected(self):
        g=RiskGate(kill_switch=False)
        self.assertFalse(g.evaluate(math.nan,100).approved)
        with self.assertRaises(ValueError): PaperBroker().submit(analyze_pair(self.a,self.b),math.inf)
    def test_invalid_quote_rejected(self):
        with self.assertRaises(ValueError): analyze_pair(Quote("A",float("nan"),100),self.b)
    def test_paper_gate_operates_by_default(self):
        g=RiskGate()
        self.assertTrue(g.approve_and_record(25,40).approved)
    def test_basic_auth(self):
        import base64
        token=base64.b64encode(b"trader:strong-pass").decode()
        self.assertTrue(valid_basic_auth("Basic "+token,"trader","strong-pass"))
        self.assertFalse(valid_basic_auth("Basic "+token,"trader","wrong"))
        self.assertFalse(valid_basic_auth("Basic malformed","trader","strong-pass"))
    def test_auth_fails_closed_without_credentials(self):
        self.assertFalse(valid_basic_auth(None,"",""))

if __name__=="__main__": unittest.main()
