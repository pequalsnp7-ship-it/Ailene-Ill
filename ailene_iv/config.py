from dataclasses import dataclass
import os

@dataclass(frozen=True)
class Settings:
    host: str = "127.0.0.1"
    port: int = 8080
    mode: str = "NORMAL"
    max_order_usd: float = 100.0
    max_daily_notional_usd: float = 500.0
    min_net_edge_bps: float = 15.0
    kill_switch: bool = True

    @classmethod
    def from_env(cls):
        mode = os.getenv("AILENE_MODE", "NORMAL").upper()
        if mode not in {"NORMAL", "ASHLYNN_NSIS"}:
            mode = "NORMAL"
        return cls(
            host=os.getenv("AILENE_HOST", "127.0.0.1"),
            port=int(os.getenv("AILENE_PORT", "8080")),
            mode=mode,
            max_order_usd=float(os.getenv("AILENE_MAX_ORDER_USD", "100")),
            max_daily_notional_usd=float(os.getenv("AILENE_MAX_DAILY_NOTIONAL_USD", "500")),
            min_net_edge_bps=float(os.getenv("AILENE_MIN_NET_EDGE_BPS", "15")),
            kill_switch=os.getenv("AILENE_KILL_SWITCH", "true").lower() not in {"0","false","no"},
        )
