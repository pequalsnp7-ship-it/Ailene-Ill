from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from threading import Lock

@dataclass(frozen=True)
class Quote:
    venue: str
    bid: float
    ask: float
    fee_bps: float = 10.0

@dataclass(frozen=True)
class Opportunity:
    buy_venue: str
    sell_venue: str
    buy_price: float
    sell_price: float
    gross_edge_bps: float
    estimated_cost_bps: float
    net_edge_bps: float

def analyze_pair(a: Quote, b: Quote, slippage_bps: float = 5.0) -> Opportunity:
    candidates = []
    for buy, sell in ((a,b),(b,a)):
        if buy.ask <= 0 or sell.bid <= 0:
            continue
        gross = (sell.bid-buy.ask)/buy.ask*10000
        costs = buy.fee_bps+sell.fee_bps+slippage_bps
        candidates.append(Opportunity(buy.venue,sell.venue,buy.ask,sell.bid,gross,costs,gross-costs))
    if not candidates:
        raise ValueError("Quotes must have positive executable prices")
    return max(candidates,key=lambda x:x.net_edge_bps)

@dataclass(frozen=True)
class RiskDecision:
    approved: bool
    reason: str

class RiskGate:
    def __init__(self,max_order_usd=100,max_daily_notional_usd=500,min_net_edge_bps=15,kill_switch=True):
        self.max_order_usd=max_order_usd
        self.max_daily_notional_usd=max_daily_notional_usd
        self.min_net_edge_bps=min_net_edge_bps
        self.kill_switch=kill_switch
        self.daily_notional=0.0
        self.lock=Lock()

    def evaluate(self,notional_usd,net_edge_bps):
        with self.lock:
            if self.kill_switch: return RiskDecision(False,"Kill switch engaged")
            if notional_usd<=0: return RiskDecision(False,"Notional must be positive")
            if notional_usd>self.max_order_usd: return RiskDecision(False,"Per-order cap exceeded")
            if self.daily_notional+notional_usd>self.max_daily_notional_usd: return RiskDecision(False,"Daily cap exceeded")
            if net_edge_bps<self.min_net_edge_bps: return RiskDecision(False,"Net edge below threshold")
            return RiskDecision(True,"Approved by paper risk policy")

    def record(self,notional_usd):
        with self.lock: self.daily_notional+=notional_usd

class PaperBroker:
    """Local simulation only. No network, wallet, signer, or live order route."""
    def __init__(self): self.fills=[]; self.lock=Lock()
    def submit(self,opportunity,notional_usd):
        if notional_usd<=0: raise ValueError("Notional must be positive")
        fill={"id":len(self.fills)+1,"timestamp":datetime.now(timezone.utc).isoformat(),
              "buy_venue":opportunity.buy_venue,"sell_venue":opportunity.sell_venue,
              "buy_price":opportunity.buy_price,"sell_price":opportunity.sell_price,
              "notional_usd":notional_usd,"net_edge_bps":opportunity.net_edge_bps,
              "execution":"PAPER_ONLY"}
        with self.lock: self.fills.append(fill)
        return fill
    def status(self):
        with self.lock: return list(self.fills)

def as_json(opportunity): return asdict(opportunity)
