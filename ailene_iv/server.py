from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse
import json
from .config import Settings
from .engine import Quote, analyze_pair, RiskGate, PaperBroker, as_json

S=Settings.from_env()
R=RiskGate(S.max_order_usd,S.max_daily_notional_usd,S.min_net_edge_bps,S.kill_switch)
B=PaperBroker()
# Clearly illustrative only; not a live feed.
Q=(Quote("Venue A",100.00,100.10,8),Quote("Venue B",100.55,100.65,8))

class Handler(BaseHTTPRequestHandler):
    def send(self,status,body,kind="application/json"):
        data=body if isinstance(body,bytes) else body.encode()
        self.send_response(status); self.send_header("Content-Type",kind)
        self.send_header("Content-Length",str(len(data))); self.send_header("Cache-Control","no-store")
        self.end_headers(); self.wfile.write(data)
    def do_GET(self):
        path=urlparse(self.path).path
        if path=="/":
            return self.send(200,Path(__file__).with_name("static").joinpath("index.html").read_bytes(),"text/html; charset=utf-8")
        if path=="/api/health": return self.send(200,'{"ok":true}')
        if path=="/api/opportunity": return self.send(200,json.dumps(as_json(analyze_pair(*Q))))
        if path=="/api/status":
            return self.send(200,json.dumps({"name":"AILENE IV","mode":S.mode,"execution":"PAPER_ONLY",
                "live_execution":False,"kill_switch":R.kill_switch,"daily_notional_usd":R.daily_notional,
                "max_daily_notional_usd":R.max_daily_notional_usd,"fills":B.status(),
                "data_source":"ILLUSTRATIVE_SAMPLE_QUOTES"}))
        return self.send(404,'{"error":"not found"}')
    def do_POST(self):
        if urlparse(self.path).path!="/api/paper-order": return self.send(404,'{"error":"not found"}')
        try:
            n=int(self.headers.get("Content-Length","0"))
            if n>4096: return self.send(413,'{"error":"request too large"}')
            payload=json.loads(self.rfile.read(n) or b"{}")
            amount=float(payload.get("notional_usd",0)); opp=analyze_pair(*Q)
            decision=R.evaluate(amount,opp.net_edge_bps)
            if not decision.approved: return self.send(403,json.dumps({"approved":False,"reason":decision.reason}))
            fill=B.submit(opp,amount); R.record(amount)
            return self.send(201,json.dumps({"approved":True,"fill":fill}))
        except (ValueError,TypeError,json.JSONDecodeError) as e:
            return self.send(400,json.dumps({"error":str(e)}))

def main():
    server=ThreadingHTTPServer((S.host,S.port),Handler)
    print(f"AILENE IV paper dashboard at http://{S.host}:{S.port}")
    server.serve_forever()
