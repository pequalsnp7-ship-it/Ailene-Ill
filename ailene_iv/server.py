"""Local dashboard server. Sample quotes are illustrative, not live market data."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
import json, os
from .engine import Quote, analyze_pair, RiskGate, PaperBroker
from .security import valid_basic_auth

HOST = os.getenv("AILENE_HOST", "127.0.0.1")
PORT = int(os.getenv("PORT", os.getenv("AILENE_PORT", "8080")))
AUTH_USER = os.getenv("AILENE_AUTH_USERNAME", "")
AUTH_PASSWORD = os.getenv("AILENE_AUTH_PASSWORD", "")
MODE = os.getenv("AILENE_MODE", "NORMAL").upper()
if MODE not in {"NORMAL", "ASHLYNN_NSIS"}: MODE = "NORMAL"
GATE = RiskGate(float(os.getenv("AILENE_MAX_ORDER_USD","100")),
                float(os.getenv("AILENE_MAX_DAILY_NOTIONAL_USD","500")),
                float(os.getenv("AILENE_MIN_NET_EDGE_BPS","15")),
                os.getenv("AILENE_KILL_SWITCH","false").lower() not in {"false","0","no"})
BROKER = PaperBroker()
QUOTES = (Quote("Venue A", 100.00, 100.10), Quote("Venue B", 100.55, 100.65))

def deployment_configuration_valid():
    return HOST in {"127.0.0.1", "localhost"} or bool(AUTH_USER and AUTH_PASSWORD)

class Handler(BaseHTTPRequestHandler):
    def send_data(self, code, body, kind="application/json", extra_headers=None):
        raw = body if isinstance(body, bytes) else body.encode()
        self.send_response(code); self.send_header("Content-Type",kind)
        self.send_header("Content-Length",str(len(raw))); self.send_header("Cache-Control","no-store")
        for key,value in (extra_headers or {}).items(): self.send_header(key,value)
        self.end_headers(); self.wfile.write(raw)

    def authorized(self):
        if HOST in {"127.0.0.1", "localhost"} and not (AUTH_USER and AUTH_PASSWORD):
            return True
        return valid_basic_auth(self.headers.get("Authorization"), AUTH_USER, AUTH_PASSWORD)

    def unauthorized(self):
        return self.send_data(401, "Authentication required", "text/plain",
                              {"WWW-Authenticate": 'Basic realm="AILENE IV", charset="UTF-8"'})

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/api/health": return self.send_data(200,'{"ok":true}')
        if not self.authorized(): return self.unauthorized()
        if path == "/":
            return self.send_data(200, Path(__file__).with_name("static").joinpath("index.html").read_bytes(),"text/html; charset=utf-8")
        if path == "/api/status":
            return self.send_data(200,json.dumps({"name":"AILENE IV","mode":MODE,"execution":"PAPER_ONLY",
                "live_execution":False,"kill_switch":GATE.kill_switch,"daily_notional_usd":GATE.daily_notional,
                "max_daily_notional_usd":GATE.max_daily_usd,"fills":BROKER.fills,"data_source":"ILLUSTRATIVE_SAMPLE_QUOTES"}))
        if path == "/api/opportunity":
            o=analyze_pair(*QUOTES)
            return self.send_data(200,json.dumps(o.__dict__))
        return self.send_data(404,'{"error":"not found"}')

    def do_POST(self):
        if not self.authorized(): return self.unauthorized()
        if urlparse(self.path).path != "/api/paper-order": return self.send_data(404,'{"error":"not found"}')
        try:
            n=int(self.headers.get("Content-Length","0"))
            if n <= 0 or n > 2048: return self.send_data(413,'{"error":"invalid request size"}')
            body=json.loads(self.rfile.read(n) or b"{}")
            amount=float(body.get("notional_usd",0)); opportunity=analyze_pair(*QUOTES)
            decision=GATE.approve_and_record(amount,opportunity.net_edge_bps)
            if not decision.approved: return self.send_data(403,json.dumps({"approved":False,"reason":decision.reason}))
            fill=BROKER.submit(opportunity,amount)
            return self.send_data(201,json.dumps({"approved":True,"fill":fill}))
        except (ValueError,TypeError,json.JSONDecodeError) as e:
            return self.send_data(400,json.dumps({"error":str(e)}))

def main():
    if not deployment_configuration_valid():
        raise RuntimeError("Public bind requires AILENE_AUTH_USERNAME and AILENE_AUTH_PASSWORD")
    print(f"AILENE IV paper dashboard at http://{HOST}:{PORT}")
    ThreadingHTTPServer((HOST,PORT),Handler).serve_forever()
