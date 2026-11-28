# FMDX Statistics Web App

Flask application for the public FMDX map and statistics pages.

It serves:

- `/` for the interactive receiver map
- `/statistics` for aggregated receiver statistics
- `/healthz` for lightweight container/process health checks
- `/api/servers` for the receiver dataset plus blacklist metadata
- `/api/stats` for computed statistics JSON

The app fetches receiver data from a remote API. Location ("hosted near")
and country come straight from the upstream `city` and `country` fields;
administrative prefixes such as "Gemeente" or "Dimos" are stripped from the
city name.

## Repository Layout

```text
.
├── fmdx_statistics/
│   ├── app.py
│   ├── cache.py
│   ├── countries.py
│   ├── detectors.py
│   ├── population.py
│   ├── receiver_blacklist.py
│   ├── receivers.py
│   ├── stats.py
│   └── tuners.py
├── data/
│   └── receiver_blacklist.yaml
├── static/
│   ├── css/style.css
│   ├── js/map.js
│   ├── favicon.png
│   └── logo-fmdx.svg
├── templates/
│   ├── _header.html
│   ├── index.html
│   └── statistics.html
├── Dockerfile
└── requirements.txt
```

## Requirements

- Python 3.14 or newer
- `pip`

Redis is optional. If `REDIS_URL` is not available or Redis cannot be reached,
the app falls back to an in-memory cache.

## Run Locally

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Start the development server:

```bash
FLASK_DEBUG=1 python -m fmdx_statistics.app
```

The app listens on `http://127.0.0.1:9090` by default.

## Configuration

Run against the remote API:

```bash
REMOTE_API_URL=https://servers.fmdx.org/api/ python -m fmdx_statistics.app
```

Environment variables:

- `REMOTE_API_URL`: remote dataset endpoint
- `CACHE_TTL`: API/cache TTL in seconds, default `60`
- `PORT`: HTTP port, default `9090`
- `REDIS_URL`: Redis connection URL, default `redis://redis:6379/0`

## Upstream Outages

If the upstream receiver feed is unavailable and there is no cached dataset,
the JSON API returns HTTP `503`. The HTML pages still render and show a warning
banner so the UI remains reachable during upstream outages.

## Docker

Build the image:

```bash
docker build -t fmdx-statistics .
```

Run it:

```bash
docker run --rm -p 9090:9090 \
  -e REMOTE_API_URL=https://servers.fmdx.org/api/ \
  fmdx-statistics
```

The container runs Gunicorn and exposes port `9090`.
Its health check uses `/healthz` instead of the main HTML pages.

### Docker Compose

For local testing with Redis:

```bash
docker compose up --build
```

The app is published on `http://127.0.0.1:9090` by default.

Optional overrides:

- `FMDX_WEB_MAP_PORT`: host port for the web app, default `9090`
- `REMOTE_API_URL`: remote dataset endpoint
- `CACHE_TTL`: cache TTL in seconds, default `60`

### Production Compose

For production-style deployment on an existing external Docker network named
`frontend`, use:

```bash
docker compose -f compose.prod.yml up --build -d
```

This file:

- exposes the app to the `frontend` Docker network instead of publishing a host port
- connects the app to the shared `frontend` network for proxy access
- keeps Redis on a private internal `backend` network used only by this stack
- uses the same `/healthz` check on container port `9090`

Before using it, ensure the external network exists:

```bash
docker network create frontend
```

## Data Files

- `data/receiver_blacklist.yaml`: receiver blacklist metadata exposed by
  `/api/servers`
