# Web Service Monitoring & Alerting Lab

A small pet project that demonstrates a containerized web service with metrics collection, log aggregation, dashboards, and alerting.

## Stack

- **Nginx** (`nginx:1.27-alpine`) — reverse proxy and web server
- **FastAPI (Python)** — demo API with `/health`, `/api/items`, `/api/flaky`, and `/metrics` endpoints
- **Python traffic generator** — sends periodic HTTP requests to generate traffic and logs
- **Prometheus** — metrics collection
- **Node Exporter** — host metrics (CPU, RAM, disk)
- **nginx-prometheus-exporter** — Nginx metrics
- **Loki + Promtail** — log collection and storage
- **Grafana** — dashboards and alert rules

## Project Structure

```text
.
├── docker-compose.yml
├── app/
│   ├── Dockerfile
│   ├── main.py
│   └── requirements.txt
├── nginx/
│   └── nginx.conf
├── prometheus/
│   ├── prometheus.yml
│   └── alerts.yml
├── promtail/
│   └── promtail-config.yml
├── grafana/
│   ├── dashboards/
│   │   └── monitoring-lab.json
│   └── provisioning/
│       ├── datasources/datasources.yml
│       ├── dashboards/dashboards.yml
│       └── alerting/alert-rules.yml
└── traffic/
    ├── Dockerfile
    └── traffic.py
```

## Requirements

- Docker
- Docker Compose

## Quick Start

Start the stack:

```bash
docker compose up -d --build
```

Check container status:

```bash
docker compose ps
```

Stop the stack:

```bash
docker compose down
```

Stop the stack and remove volumes (Prometheus/Grafana/Loki data):

```bash
docker compose down -v
```

## Services

| Service | URL | Description |
|---|---|---|
| Web (Nginx) | http://localhost:8080 | Reverse proxy in front of the demo API |
| Demo API health | http://localhost:8080/health | Health endpoint |
| Demo API flaky endpoint | http://localhost:8080/api/flaky | Returns 404/500 responses periodically |
| Prometheus | http://localhost:9090 | Metrics and alert rules |
| Grafana | http://localhost:3000 | Login: `admin` / Password: `admin` |
| Loki | http://localhost:3100/ready | Loki API readiness endpoint |
| Node Exporter | http://localhost:9100/metrics | Host metrics |
| Nginx Exporter | http://localhost:9113/metrics | Nginx metrics |

## Monitoring

### Grafana

After signing in to Grafana (`admin` / `admin`):

- Dashboard: **Dashboards -> Monitoring Lab -> Monitoring Lab - Nginx / App / Node**
- Alerts: **Alerting -> Alert rules -> Monitoring Lab**

The dashboard includes:
- application and Nginx exporter availability
- request rate and 5xx error ratio
- host CPU / memory / disk usage
- Nginx connection and request metrics
- Nginx and container logs (Loki)

### Prometheus

Prometheus targets and rules are available at:

- **Status -> Targets**
- **Status -> Rules**

Configured alert rules:
- `DemoAppDown` — demo API scrape target is down for more than 1 minute
- `NginxExporterDown` — Nginx exporter scrape target is down for more than 1 minute
- `High5xxErrorRate` — 5xx response ratio is above 5% for 2 minutes

## Logs

View service logs with Docker Compose:

```bash
docker compose logs -f nginx
docker compose logs -f app
docker compose logs -f traffic
docker compose logs -f promtail
```
