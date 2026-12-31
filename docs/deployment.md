# Deployment

RankaPanka ist ein einzelner Docker-Container. Er bringt Python, docling samt Modellen, Quarto
und die Erweiterung `quarto-scientific-writing` mit; zur Laufzeit wird nichts nachgeladen.

> **Vorher lesen:** Der Dienst prüft die Inhalte hochgeladener Dokumente nicht und hat keine
> Benutzerverwaltung außer optionalem HTTP Basic Auth. **Nicht ins offene Internet stellen** —
> siehe Warnung in der [README](../README.md). Alle Wege unten enden deshalb mit dem Abschnitt
> [Zugang schützen](#zugang-schützen).

## Gemeinsamkeiten aller Wege

| Punkt | Wert |
|---|---|
| Architektur | **amd64** (Quarto-Release und PyTorch-CPU sind x86_64) |
| Speicher | mindestens **2 GB RAM**, empfohlen 4 GB; 1–2 vCPU |
| Port | **8000** (im Container fest) |
| Healthcheck | `GET /health` → `{"status": "ok"}` |
| Instanzen | **genau eine** — die Warteschlange liegt im Prozessspeicher |
| Volumes | **keine** — Uploads und Ergebnisse liegen in der Schreibschicht und sind mit jedem Neu-Deploy weg |
| Einstellungen | Umgebungsvariablen, siehe [README](../README.md#konfiguration) |
| Daten | flüchtig; Aufbewahrung `RANKAPANKA_RETENTION_HOURS` (Voreinstellung 24 h) räumt nur im laufenden Container auf |

## 1. Abbild bauen

```bash
docker build -t rankapanka:latest .
```

Auf Apple Silicon (arm64) oder für einen amd64-Zielhost:

```bash
docker build --platform linux/amd64 -t rankapanka:latest .
```

Was beim Bauen passiert:

- `python:3.12-slim` als Basis, Quarto als offizielles `.deb`-Release (`ARG QUARTO_VERSION`,
  Voreinstellung `1.9.36`), Abhängigkeiten per `uv sync --frozen --no-dev`.
- `scripts/prewarm.py` wandelt die Fixtures und legt die docling-Modelle (Layout, TableFormer)
  in den Cache — deshalb dauert der erste Build einige Minuten und ist das Abbild groß.
- Die Erweiterung liegt unter `_extensions/lsbjordao/scientific-writing/` und wird mitkopiert.
- Der Container startet als root und schreibt nach `/data` (`RANKAPANKA_DATA_DIR`).

## 2. Docker direkt

```bash
docker run -d --name rankapanka -p 8000:8000 \
  -e RANKAPANKA_BASIC_AUTH_USER=rankapanka \
  -e RANKAPANKA_BASIC_AUTH_PASSWORD='bitte-aendern' \
  --restart unless-stopped \
  rankapanka:latest
```

- Ohne die beiden `BASIC_AUTH`-Variablen ist der Dienst offen.
- `-p 127.0.0.1:8000:8000` bindet den Port nur lokal; davor gehört ein Reverse Proxy mit TLS
  und Login (siehe [Zugang schützen](#zugang-schützen)).
- Kein `-v` nötig — ein Volume würde Uploads überleben lassen, das ist nicht gewollt.
- Aktualisieren: neues Abbild bauen, `docker rm -f rankapanka`, neu starten. Die alten Aufträge
  sind dann weg.

## 3. Docker Compose

`compose.yaml` liegt im Repo (Port 8000, Healthcheck, 4-GB-Limit, kein Volume):

```bash
docker compose up -d --build
docker compose logs -f
docker compose down
```

Zugangsdaten und Grenzen stehen in der Datei oder in einer `.env` daneben
(`RANKAPANKA_BASIC_AUTH_USER=…`); Compose reicht sie an den Container weiter.

## 4. CapRover

Das Repo enthält `captain-definition` (Schema-Version 2, zeigt auf `./Dockerfile`).

1. Im CapRover-Dashboard eine App anlegen (z. B. `rankapanka`).
2. **Container-Http-Port** auf `8000` setzen, **Instanzen** auf `1`, **kein Volume** anlegen.
3. Umgebungsvariablen setzen (mindestens `RANKAPANKA_BASIC_AUTH_USER` und
   `RANKAPANKA_BASIC_AUTH_PASSWORD`), danach speichern und neu deployen.
4. Ausliefern, eines von beiden:
   - CLI: `npx caprover deploy -a rankapanka -u https://captain.example.org` (fragt nach dem
     Passwort oder nimmt `CAPROVER_PASSWORD`), oder
   - Dashboard → App → Deployment → **Method 3 (Captain Definition)**: Tarball des Projekts
     hochladen (`tar -czf rankapanka.tar.gz --exclude .git --exclude .venv --exclude data .`).
5. HTTPS einschalten (CapRover holt das Zertifikat) — aber siehe Zugangsschutz: TLS ersetzt
   kein Login.

## 5. Kubernetes

`deploy/kubernetes.yaml` enthält ein Deployment (1 Replikat, `Recreate`, Readiness- und
Liveness-Probe auf `/health`, 2–4 GiB RAM) und einen Service auf Port 80 → 8000.

```bash
docker build --platform linux/amd64 -t registry.example.org/rankapanka:0.1.0 .
docker push registry.example.org/rankapanka:0.1.0
# image in deploy/kubernetes.yaml eintragen, dann:
kubectl apply -f deploy/kubernetes.yaml
kubectl port-forward svc/rankapanka 8000:80
```

- Zugangsdaten als Secret (`kubectl create secret generic rankapanka --from-literal=user=… --from-literal=password=…`)
  und im Manifest einbinden (die auskommentierten Zeilen zeigen, wie).
- Ein Ingress (nginx, Traefik) mit TLS davor; ohne Ingress ist der Dienst nur clusterintern
  erreichbar.
- Nicht auf mehrere Replikate skalieren — die Warteschlange ist pro Prozess.

## 6. Docker-PaaS

Plattformen, die ein `Dockerfile` bauen (Render, Railway, Fly.io, Northflank, Dokploy …), brauchen
dieselben Angaben:

- **Dockerfile** im Wurzelverzeichnis, **Port 8000**, Healthcheck-Pfad **`/health`**
- **amd64**, mindestens **2 GB RAM** (sonst bricht docling beim Laden der Modelle ab)
- **ein** Replikat, **keine** persistente Platte
- Umgebungsvariablen aus der [Konfiguration](../README.md#konfiguration)

**Render:** „New → Web Service“, Repository verbinden, Runtime „Docker“, Health Check Path
`/health`, Instance Type mit mindestens 2 GB RAM, keine Disk.

**Railway:** Projekt aus dem Repository, „Deploy from Dockerfile“; unter *Variables* die
`RANKAPANKA_*`-Variablen setzen; das Ziel-Port-Detecting erkennt 8000, notfalls
`PORT`-Erwartung mit `--port 8000` im Startbefehl abdecken (das Abbild startet fest auf 8000).

**Fly.io:** `fly launch --no-deploy` erzeugt eine `fly.toml`; darin anpassen:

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

`auto_stop_machines` ist in Ordnung: der Dienst ist zustandslos, nur laufende Aufträge gehen
beim Stoppen verloren.

## Zugang schützen

Der Dienst ist ein Werkzeug für einen kleinen Kreis. Drei Schichten, am besten kombiniert:

1. **HTTP Basic Auth im Dienst** — `RANKAPANKA_BASIC_AUTH_USER` und
   `RANKAPANKA_BASIC_AUTH_PASSWORD` setzen. Schützt alle Pfade außer `/health`.
2. **Netz** — nur im Intranet oder Tailnet/WireGuard erreichbar lassen, keine öffentliche
   Portfreigabe.
3. **Reverse Proxy mit Login und TLS** — z. B. Caddy mit `basic_auth`, nginx mit
   `auth_basic`, oder ein SSO-Proxy (oauth2-proxy, Authelia).

Beispiel Caddy (setzt TLS automatisch und verlangt zusätzlich ein Passwort):

```caddy
rankapanka.example.org {
    basic_auth {
        rankapanka $2a$14$…   # caddy hash-password
    }
    reverse_proxy 127.0.0.1:8000
}
```

Außerdem: Ratenbegrenzung im Proxy setzen (der Dienst hat keine), `RANKAPANKA_MAX_UPLOAD_MB`
klein halten und die Logs im Blick behalten.

## Betrieb und Aktualisierung

- **Logs:** `docker logs -f rankapanka` bzw. die Log-Ansicht der Plattform.
- **Neustart:** `docker restart rankapanka`; offene Aufträge gehen verloren, die Startseite ist
  sofort wieder da.
- **Neue Version:** Abbild neu bauen, Container ersetzen (oder neu deployen). Damit sind alle
  hochgeladenen Dokumente und gerenderten Seiten gelöscht — das ist die gewollte Aufbewahrung.
- **Backup:** nicht nötig, es gibt keinen Zustand außerhalb des Containers.
- **Fehlersuche:**
  - `502`/Verbindung abgelehnt → falscher Port (8000) oder der Container läuft noch im
    Modell-Laden (erste Anfrage nach Start kann dauern).
  - `exec format error` → Abbild für arm64 gebaut, Ziel ist amd64 (`--platform linux/amd64`).
  - Absturz beim Hochladen → zu wenig RAM (unter 2 GB).
  - `quarto ist nicht installiert` → im Container fehlt Quarto; nur beim lokalen Entwickeln
    relevant (`quarto --version` im `PATH`).
