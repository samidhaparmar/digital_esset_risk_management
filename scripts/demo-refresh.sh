#!/usr/bin/env bash

set -euo pipefail

docker compose exec backend python -m app.seed
docker compose exec backend python -c "from app.tasks.dispatcher import enqueue_refresh_pipeline; print(enqueue_refresh_pipeline())"
