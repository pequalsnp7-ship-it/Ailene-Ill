# AILENE IV — Deterministic Arbitrage Workbench

A local-first arbitrage dashboard and paper-execution foundation.

## Release status
This release is paper-only. It does **not** connect to a live broker, DEX, wallet, signer, or blockchain RPC, and cannot submit live orders. The dashboard labels its sample quotes as illustrative. Your separate eight-month test history has not yet been imported or independently verified in this repository.

## Run locally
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

## Deploy the paper dashboard on Render
The repository includes `render.yaml`. After connecting your Render account:
1. Create a new Blueprint deployment and select this repository.
2. Select branch `ailene-iv-foundation` while the pull request remains open.
3. When Render requests the two secret environment values, set `AILENE_AUTH_USERNAME` and `AILENE_AUTH_PASSWORD`. Use a unique, long password; do not put either value in GitHub or this repository.
4. Deploy and wait for the `/api/health` check to pass.
5. Open the service URL and sign in with the Basic Auth username and password you configured.

The dashboard requires authentication when bound to a public interface. The health endpoint exposes only a minimal health response. Keep the service in paper mode; hosting it does not enable live orders.

## Controls
- NORMAL / ASHLYNN_NSIS mode setting; M-311 is an optional signal adapter boundary, not the trading engine.
- Deterministic bid/ask spread calculation net of fee and slippage assumptions.
- Independent risk gate with order and daily notional limits, minimum edge, finite-value validation, and emergency kill switch.
- Atomic notional reservation prevents simultaneous paper requests from exceeding the configured daily limit.
- Paper-only broker; no network or signing implementation.
- `AILENE_KILL_SWITCH=true` blocks paper orders. The default is false for paper testing; live execution remains unavailable regardless of this setting.
- No secrets in source. `.env` and key material are ignored by Git.

## Before live integrations
A live adapter requires separate implementation and testing for the selected broker/chain, verified market data, custody/signing, account permissions, capital limits, order validation, transaction simulation, reconciliation, monitoring, and applicable regulatory obligations. This repository does not currently provide live trading.
