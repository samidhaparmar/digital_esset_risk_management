# Architecture Foundation

This repository uses a simple monorepo layout for the initial MVP foundation.

## Components

- `frontend/`: Flutter Web application shell
- `backend/`: FastAPI service and worker scaffold
- `infra/nginx/`: Reverse proxy configuration
- `docs/`: Project documentation

## Request Flow

- Browser requests `/` through Nginx
- Nginx proxies `/` to the frontend container
- Nginx proxies `/api/*` to the backend container

## Background Processing

- Redis is used as the message broker
- RQ worker is prepared for asynchronous jobs

## Scope

This phase establishes only the project foundation and runtime plumbing.
