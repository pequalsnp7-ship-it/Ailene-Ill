"""Deterministic spread analysis, independent risk gate, and paper broker."""
from dataclasses import dataclass
from datetime import datetime, timezone
from math import isfinite
from threading import Lock

@dataclass(frozen=True)
class Quote:
    venue: str
    bid: float
    ask: float
    fee_bps: float = 8.0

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
    for q in (a, b):
        if not all(isfinite(v) for v in (q.bid, q.ask, q.fee_bps)):
            raise ValueError("Quote values must be finite")
        if q.bid <= 0 or q.ask <= 0 or q.fee_bps < 0:
            raise ValueError("Quotes require positive prices and non-negative fees")
    if not isfinite(slippage_bps) or slippage_bps < 0:
        raise ValueError("Slippage must be finite and non-negative")
    options = []
    for buy, sell in ((a, b), (b, a)):
        gross = (sell.bid - buy.ask) / buy.ask * 10000
        costs = buy.fee_bps + sell.fee_bps + slippage_bps
        options.append(Opportunity(buy.venue, sell.venue, buy.ask, sell.bid,
                                   gross, costs, gross - costs))
    return max(options, key=lambda x: x.net_edge_bps)

@dataclass(frozen=True)
class RiskDecision:
    approved: bool
    reason: str

class RiskGate:
    def __init__(self, max_order_usd=100.0, max_daily_usd=500.0,
                 min_edge_bps=15.0, kill_switch=False):
        if not all(isfinite(v) for v in (max_order_usd, max_daily_usd, min_edge_bps)):
            raise ValueError("Risk limits must be finite")
        if max_order_usd <= 0 or max_daily_usd <= 0 or min_edge_bps < 0:
            raise ValueError("Risk limits must be positive; minimum edge cannot be negative")
        self.max_order_usd = max_order_usd
        self.max_daily_usd = max_daily_usd
        self.min_edge_bps = min_edge_bps
        self.kill_switch = kill_switch
        self.daily_notional = 0.0
        self.lock = Lock()

    def _decision(self, notional, edge):
        if self.kill_switch: return RiskDecision(False, "Kill switch engaged")
        if not isfinite(notional) or not isfinite(edge): return RiskDecision(False, "Values must be finite")
        if notional <= 0: return RiskDecision(False, "Notional must be positive")
        if notional > self.max_order_usd: return RiskDecision(False, "Order limit exceeded")
        if self.daily_notional + notional > self.max_daily_usd: return RiskDecision(False, "Daily limit exceeded")
        if edge < self.min_edge_bps: return RiskDecision(False, "Net edge below threshold")
        return RiskDecision(True, "Approved by paper risk policy")

    def evaluate(self, notional, edge):
        with self.lock:
            return self._decision(notional, edge)

    def approve_and_record(self, notional, edge):
        """Atomically check and reserve paper notional to prevent concurrent limit overruns."""
        with self.lock:
            decision = self._decision(notional, edge)
            if decision.approved:
                self.daily_notional += notional
            return decision

    def record(self, notional):
        if not isfinite(notional) or notional <= 0:
            raise ValueError("Recorded notional must be finite and positive")
        with self.lock:
            self.daily_notional += notional

class PaperBroker:
    """Local simulation only; contains no network or signing implementation."""
    def __init__(self):
        self.fills, self.lock = [], Lock()

    def submit(self, opportunity, notional):
        if not isfinite(notional) or notional <= 0:
            raise ValueError("Notional must be finite and positive")
        with self.lock:
            fill = {"id": len(self.fills)+1, "timestamp": datetime.now(timezone.utc).isoformat(),
                    "buy_venue": opportunity.buy_venue, "sell_venue": opportunity.sell_venue,
                    "buy_price": opportunity.buy_price, "sell_price": opportunity.sell_price,
                    "notional_usd": notional, "estimated_net_edge_bps": opportunity.net_edge_bps,
                    "execution": "PAPER_ONLY"}
            self.fills.append(fill)
            return fill
