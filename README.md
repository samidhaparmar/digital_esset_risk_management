# Institutional Digital Asset Surveillance & Risk Terminal

Dockerized MVP for institutional digital asset surveillance workflows with:

- Flutter Web frontend
- FastAPI backend
- PostgreSQL
- Redis
- RQ worker
- Nginx reverse proxy

## Repository Layout

```text
.
├── backend/         FastAPI app, SQLAlchemy models, Alembic migrations, analytics, auth, tasks
├── docs/            Lightweight architecture notes
├── frontend/        Flutter Web terminal UI
├── infra/nginx/     Reverse proxy configuration
├── .env.example     Runtime configuration template
├── docker-compose.yml
└── README.md
```

## Implemented Areas

### Frontend

- Login flow with token persistence and logout
- Overview Dashboard
- Market Surveillance
- Wallet Intelligence
- Alerts & Investigation
- Dark terminal-style shell with left navigation
- Real analyst-style charts for price, volume, severity mix, wallet activity, and signal history
- Dio-based API integration with Riverpod state and go_router route protection

### Backend

- JWT login and current-user endpoint
- Protected API routes
- SQLAlchemy 2.x models and Alembic migrations
- Demo seed data for users, assets, wallets, flows, signals, alerts, investigations, and notes
- Provider-based market ingestion with CoinGecko normalization into `market_ticks`
- Provider-based Ethereum wallet flow ingestion with Etherscan normalization into `wallet_flows`
- Analytics signal generation and alert generation
- Investigation workflow for alert detail, status updates, and notes
- Redis + RQ worker jobs for market refresh, wallet flow refresh, analytics, and alert runs

### API Areas

- `GET /api/v1/health`
- `POST /api/v1/auth/login`
- `GET /api/v1/auth/me`
- `POST /api/v1/auth/logout`
- `GET /api/v1/markets/assets`
- `GET /api/v1/markets/assets/{asset_id}/signals`
- `GET /api/v1/wallets`
- `GET /api/v1/wallets/{wallet_id}/signals`
- `GET /api/v1/alerts`
- `GET /api/v1/alerts/{alert_id}`
- `PATCH /api/v1/alerts/{alert_id}/status`
- `POST /api/v1/alerts/{alert_id}/notes`
- `GET /api/v1/investigations/{investigation_id}`

## Running With Docker

1. Optionally copy the environment template:

```bash
cp .env.example .env
```

2. Build and start the stack:

```bash
docker compose up --build
```

The backend applies migrations and seeds the demo dataset automatically on first launch.

3. Open the application:

- Frontend launch URL: `http://localhost:8080`
- Direct login URL: `http://localhost:8080/login`
- Backend health: `http://localhost:8080/api/v1/health`

4. For a clean demo reset from scratch:

```bash
./scripts/demo-reset.sh
```

5. If you need to reseed or refresh the current running demo state:

```bash
./scripts/demo-refresh.sh
```

6. If you need to reseed demo data against a fresh database manually:

```bash
docker compose exec backend python -m app.seed
```

7. To trigger the full refresh pipeline manually:

```bash
docker compose exec backend python -c "from app.tasks.dispatcher import enqueue_refresh_pipeline; print(enqueue_refresh_pipeline())"
```

8. To run the backend API smoke tests inside Docker:

```bash
docker compose run --rm backend pytest tests -q
```

## Services

- `frontend`: builds the Flutter Web app and serves it from Nginx
- `backend`: runs Alembic migrations, then starts FastAPI
- `worker`: starts the RQ worker with the same shared config and database access as the backend
- `postgres`: primary application database
- `redis`: queue broker for RQ
- `nginx`: public entrypoint routing `/` to frontend and `/api/*` to backend

## Real Data Providers

- Market data: CoinGecko
- Blockchain data: Etherscan for Ethereum wallet transfer activity

### Environment Variables

- `INGESTION_MODE`: `auto`, `real`, or `demo`
- `INGESTION_ENABLE_DEMO_FALLBACK`: controls fallback to demo ingestion when real providers are unavailable
- `INGESTION_HTTP_TIMEOUT_SECONDS`: outbound timeout for provider requests
- `INGESTION_HTTP_USER_AGENT`: shared User-Agent header for provider calls
- `MARKET_DATA_PROVIDER`: currently `coingecko`
- `MARKET_DATA_BASE_URL`: CoinGecko API base URL
- `MARKET_DATA_API_KEY`: optional CoinGecko API key, sent as the appropriate demo or pro header for the configured base URL
- `MARKET_DATA_ASSET_MAP`: symbol-to-provider-id mapping such as `BTC:bitcoin,ETH:ethereum`
- `BLOCKCHAIN_DATA_PROVIDER`: currently `etherscan`
- `BLOCKCHAIN_DATA_BASE_URL`: Etherscan API base URL
- `BLOCKCHAIN_API_KEY`: required for real blockchain ingestion
- `BLOCKCHAIN_CHAIN_ID`: blockchain network id, default `1` for Ethereum mainnet
- `BLOCKCHAIN_START_BLOCK`: optional lower block bound for wallet history queries
- `BLOCKCHAIN_MAX_TRANSACTIONS_PER_WALLET`: recent transaction fetch limit per monitored wallet

### Real vs Demo Behavior

- Default mode is `auto`
- `auto` tries real providers first and falls back to the existing demo refresh path when configuration is missing or providers fail
- `real` requires the providers to succeed and surfaces ingestion errors
- `demo` uses the original synthetic refresh path only
- Real market refreshes deduplicate stale CoinGecko snapshots by asset and timestamp so repeat worker runs do not store the same tick twice
- Real wallet refreshes deduplicate transfer ingestion by `tx_hash`, using Etherscan native Ethereum transactions for monitored ETH wallets

To force real-mode refreshes in Docker, set at least:

```bash
INGESTION_MODE=real
BLOCKCHAIN_API_KEY=your_etherscan_key
```

CoinGecko can be used without an API key on the public base URL, but a key can be supplied if you are using CoinGecko demo/pro access.

## Demo Login

- Email: `analyst@example.com`
- Password: `DemoPassword123!`

The demo user is created by the seed process and is prefilled on the login screen. Freshly seeded databases and upgraded demo databases are both intended to support this login.

## Current Status Model

- `new`
- `under_review`
- `closed`

These statuses are used consistently for alerts and investigations in the current MVP.

## Current Limitations

- Charts are implemented for the current dashboard views, but they are still lightweight MVP charts rather than a full exploration or charting suite
- Only one market provider and one blockchain provider are implemented in this phase
- Wallet flow ingestion is currently Ethereum-focused and uses Etherscan native transaction history for monitored ETH wallets
- If `BLOCKCHAIN_API_KEY` is not configured, wallet refresh falls back to demo behavior in `auto` mode
- RQ jobs are triggerable, but there is no recurring scheduler service yet
- The stack is MVP-focused and does not include advanced permissions or full user management
- The backend test suite is focused on core API flows and does not yet cover analytics math, ingestion providers, or the Flutter UI widget tree end to end

## Demo Walkthrough

For a quick reviewer or interviewer walkthrough:

1. Start the stack with `docker compose up --build` or use `./scripts/demo-reset.sh` for a clean reset
2. Open [http://localhost:8080](http://localhost:8080)
3. Sign in with `analyst@example.com` / `DemoPassword123!`
4. Review the Overview Dashboard first for the seeded summary cards, recent queue, and default briefing panels
5. Open Market Surveillance to show a selected asset with price, volume, and signal history immediately visible
6. Open Wallet Intelligence to show monitored wallets, transfer history, counterparties, and entity hints without extra setup
7. Open Alerts & Investigation to show the richest case file, triage intelligence, generated summary, notes, and activity
8. Run `./scripts/demo-refresh.sh` if you want to refresh seeded/provider-backed data before presenting

## Demo Presentation Notes

- The `/` route now lands cleanly in the login or overview flow depending on auth state
- The login page ships with demo credentials prefilled for first-time demos
- Fresh seed data now includes multiple assets, monitored wallets, wallet flow histories, alerts, investigations, and notes so the platform looks active immediately after sign-in
- The strongest presentation pages right now are:
  - Overview Dashboard
  - Wallet Intelligence
  - Alerts & Investigation
