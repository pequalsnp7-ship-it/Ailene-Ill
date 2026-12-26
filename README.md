# AILENE IV — Deterministic Arbitrage Workbench

A local-first arbitrage dashboard and paper-execution foundation.

## Release status
This branch establishes the application foundation. It does **not** connect to a live broker, DEX, wallet, signer, or blockchain RPC, and cannot submit live orders. The dashboard labels its sample quotes as illustrative. Your separate eight-month test history has not yet been imported or independently verified in this repository.

## Run
Python 3.11+:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e .
cp .env.example .env
python -m ailene_iv
``
Open http://127.0.0.1:8080.

Run tests: `python -m unittest discover -s tests -v`

## Design
- NORMAL / ASHLYNN_NSIS mode setting; M-311 is an optional signal adapter boundary, not the trading engine.
- Deterministic bid/ask spread calculation net of fee and slippage assumptions.
- Independent risk gate with order and daily notional limits, minimum edge, and kill switch.
- Paper-only broker and audit-style fill records.
- No secrets in source. `.env` and key material are ignored by Git.

Live integrations require a separate implementation and review for the selected broker/chain, market-data integrity, custody/signing, permissions, capital limits, order validation, reconciliation, monitoring, and applicable regulatory obligations.
