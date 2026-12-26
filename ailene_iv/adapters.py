"""Integration boundaries only; live trading is intentionally not implemented."""
class M311SignalAdapter:
    """Optional Ashlynn NSIS / M-311 signal source; not the trader itself."""
    def score_state(self, boolean_state):
        raise NotImplementedError

class MarketDataAdapter:
    def get_quotes(self, symbol):
        raise NotImplementedError

class PimlicoAccountAdapter:
    """ERC-4337 account abstraction interface; no signer or transaction route."""
    def account_status(self):
        raise NotImplementedError

class LiveExecutionUnavailable(RuntimeError):
    pass

def require_live_execution():
    raise LiveExecutionUnavailable("Live execution is not implemented in this release.")
