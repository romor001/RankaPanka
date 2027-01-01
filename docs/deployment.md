# Deployment

RankaPanka is a single Docker container. It ships Python, docling with its models, Quarto and
the `quarto-scientific-writing` extension; nothing is downloaded at runtime.

> **Read this first:** the service does not check the content of uploaded documents and has no
> user management beyond optional HTTP Basic Auth. **Do not expose it to the open internet** —
> see the warning in the [README](../README.md). Every route below therefore ends with the
> section [Protecting access](#protecting-access).

## Common to all routes

| Item | Value |
|---|---|
| Architecture | **amd64** (Quarto release and PyTorch CPU wheels are x86_64) |
| Memory | at least **2 GB RAM**, 4 GB recommended; 1–2 vCPU |
| Port | **8000** (fixed inside the container) |
| Health check | `GET /health` → `{"status": "ok"}` |
| Instances | **exactly one** — the queue lives in process memory |
| Volumes | **none** — uploads and results sit in the writable layer and are gone with every redeploy |
| Settings | environment variables, see [README](../README.md#configuration) |
| Data | ephemeral; retention `RANKAPANKA_RETENTION_HOURS` (default 24 h) only cleans up inside a running container |

## 1. Build the image

```bash
docker build -t rankapanka:latest .
```

On Apple Silicon (arm64) or for an amd64 target host:

```bash
docker build --platform linux/amd64 -t rankapanka:latest .
```

What happens during the build:

- `python:3.12-slim` as the base, Quarto from the official `.deb` release (`ARG QUARTO_VERSION`,
  default `1.9.36`), dependencies via `uv sync --frozen --no-dev`.
- `scripts/prewarm.py` converts the fixtures and pulls the docling models (layout, TableFormer)
  into the cache — which is why the first build takes a few minutes and the image is large.
- The extension lives under `_extensions/lsbjordao/scientific-writing/` and is copied along.
- The container starts as root and writes to `/data` (`RANKAPANKA_DATA_DIR`).

## 2. Docker directly

```bash
docker run -d --name rankapanka -p 8000:8000 \
  -e RANKAPANKA_BASIC_AUTH_USER=rankapanka \
  -e RANKAPANKA_BASIC_AUTH_PASSWORD='change-me' \
  --restart unless-stopped \
  rankapanka:latest
```

- Without the two `BASIC_AUTH` variables the service is open.
- `-p 127.0.0.1:8000:8000` binds the port to localhost only; put a reverse proxy with TLS and
  login in front (see [Protecting access](#protecting-access)).
- No `-v` needed — a volume would let uploads survive, which is not wanted.
- Updating: build a new image, `docker rm -f rankapanka`, start it again. The old jobs are gone
  at that point.

## 3. Docker Compose

`compose.yaml` is in the repo (port 8000, health check, 4 GB limit, no volume):

```bash
docker compose up -d --build
docker compose logs -f
docker compose down
```

Credentials and limits go into the file or a `.env` next to it
(`RANKAPANKA_BASIC_AUTH_USER=…`); Compose passes them to the container.

## 4. CapRover

The repo contains `captain-definition` (schema version 2, pointing at `./Dockerfile`).

1. Create an app in the CapRover dashboard (e.g. `rankapanka`).
2. Set the **container HTTP port** to `8000`, **instances** to `1`, and add **no volume**.
3. Set the environment variables (at least `RANKAPANKA_BASIC_AUTH_USER` and
   `RANKAPANKA_BASIC_AUTH_PASSWORD`), then save and redeploy.
4. Deploy, either way:
   - CLI: `npx caprover deploy -a rankapanka -u https://captain.example.org` (asks for the
     password or takes `CAPROVER_PASSWORD`), or
   - dashboard → app → Deployment → **Method 3 (Captain Definition)**: upload a tarball of the
     project (`tar -czf rankapanka.tar.gz --exclude .git --exclude .venv --exclude data .`).
5. Turn on HTTPS (CapRover fetches the certificate) — but see access protection: TLS does not
   replace a login.

## 5. Kubernetes

`deploy/kubernetes.yaml` contains a Deployment (1 replica, `Recreate`, readiness and liveness
probes on `/health`, 2–4 GiB RAM) and a Service on port 80 → 8000.

```bash
docker build --platform linux/amd64 -t registry.example.org/rankapanka:0.1.0 .
docker push registry.example.org/rankapanka:0.1.0
# put the image into deploy/kubernetes.yaml, then:
kubectl apply -f deploy/kubernetes.yaml
kubectl port-forward svc/rankapanka 8000:80
```

- Put the credentials in a Secret (`kubectl create secret generic rankapanka --from-literal=user=… --from-literal=password=…`)
  and wire it into the manifest (the commented lines show how).
- Put an Ingress (nginx, Traefik) with TLS in front; without an Ingress the service is reachable
  inside the cluster only.
- Do not scale to several replicas — the queue is per process.

## 6. Docker PaaS

Platforms that build a `Dockerfile` (Render, Railway, Fly.io, Northflank, Dokploy …) need the
same information:

- **Dockerfile** at the repository root, **port 8000**, health check path **`/health`**
- **amd64**, at least **2 GB RAM** (otherwise docling dies while loading the models)
- **one** replica, **no** persistent disk
- environment variables from [Configuration](../README.md#configuration)

**Render:** "New → Web Service", connect the repository, runtime "Docker", health check path
`/health`, instance type with at least 2 GB RAM, no disk.

**Railway:** project from the repository, "Deploy from Dockerfile"; set the `RANKAPANKA_*`
variables under *Variables*; target port detection finds 8000, at worst cover a `PORT`
expectation with `--port 8000` in the start command (the image starts on 8000 regardless).

**Fly.io:** `fly launch --no-deploy` creates a `fly.toml`; adjust it:

```toml
app = "rankapanka"
primary_region = "fra"

[build]
  dockerfile = "Dockerfile"

[env]
  RANKAPANKA_LANG = "en-US"

[http_service]
  internal_port = 8000
  force_https = true
  auto_stop_machines = "stop"
  auto_start_machines = true
  min_machines_running = 0

[[vm]]
  size = "shared-cpu-2x"
  memory = "2gb"
```

```bash
fly secrets set RANKAPANKA_BASIC_AUTH_USER=rankapanka RANKAPANKA_BASIC_AUTH_PASSWORD='…'
fly deploy
```

`auto_stop_machines` is fine: the service is stateless, only running jobs are lost when it
stops.

## Protecting access

The service is a tool for a small circle. Three layers, best combined:

1. **HTTP Basic Auth in the service** — set `RANKAPANKA_BASIC_AUTH_USER` and
   `RANKAPANKA_BASIC_AUTH_PASSWORD`. Protects every path except `/health`.
2. **Network** — keep it reachable only from the intranet or a tailnet/WireGuard, no public
   port forwarding.
3. **Reverse proxy with login and TLS** — e.g. Caddy with `basic_auth`, nginx with
   `auth_basic`, or an SSO proxy (oauth2-proxy, Authelia).

Caddy example (sets up TLS automatically and asks for a password on top):

```caddy
rankapanka.example.org {
    basic_auth {
        rankapanka $2a$14$…   # caddy hash-password
    }
    reverse_proxy 127.0.0.1:8000
}
```

Also: rate-limit in the proxy (the service has none), keep `RANKAPANKA_MAX_UPLOAD_MB` small, and
watch the logs.

## Operation and updates

- **Logs:** `docker logs -f rankapanka` or the log view of the platform.
- **Restart:** `docker restart rankapanka`; running jobs are lost, the start page is back
  immediately.
- **New version:** build the image again, replace (or redeploy) the container. That deletes all
  uploaded documents and rendered pages — the retention is meant to work that way.
- **Backup:** not needed, there is no state outside the container.
- **Troubleshooting:**
  - `502`/connection refused → wrong port (8000), or the container is still loading models (the
    first request after a start can take a while).
  - `exec format error` → image built for arm64, target is amd64 (`--platform linux/amd64`).
  - crash on upload → not enough RAM (below 2 GB).
  - `quarto is not installed` → Quarto missing in the container; only relevant for local
    development (`quarto --version` in `PATH`).
