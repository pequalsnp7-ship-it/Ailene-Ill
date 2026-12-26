# AILENE IV — Deterministic Arbitrage Workbench

AILENE IV is a local trading-workbench foundation: deterministic cross-venue spread analysis, a separately evaluated risk gate, a browser dashboard, and paper-only simulated execution.

## Release boundary
This branch is a **paper-trading foundation**, not a live deployment. It does not connect to exchanges, DEXs, wallets, signers, RPC endpoints, or submit transactions. The dashboard labels its quotes as illustrative sample data. No live-trading capability is implemented.

The original repository contained only a short README. This commit does not claim to contain the user's separate eight-month test history; those test logs and results must be imported before they can be represented as part of this repository's verification record.

## Run
Python 3.11+:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
cp .env.example .env
python -m ailene_iv
```
Open http://127.0.0.1:8080.

## Test
```bash
python -m unittest discover -s tests -v
```

## Architecture
- NORMAL / ASHLYNN_NSIS mode selector.
- Optional M-311 signal adapter interface; M-311 is not the trading engine or a theorem assumption.
- Deterministic bid/ask spread calculation after fee and slippage assumptions.
- Independent risk gate: kill switch, per-order cap, daily notional cap, minimum net edge.
- Paper broker with in-memory simulated fills.
- Local dashboard and JSON endpoints.
- Pimlico/ERC-4337 boundary is an interface only; no signing or transaction submission.

## Before a live adapter is built
Select the chain and venues; specify market-data source and freshness requirements; define custody/signing, wallet permissions, capital allocation, loss limits, transaction simulation/reconciliation, monitoring, audit retention, and emergency shutdown. Live routing must be a separately reviewed, explicitly authorized implementation. Never commit private keys, seed phrases, API tokens, or `.env`.
