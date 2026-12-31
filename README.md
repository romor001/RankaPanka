# RankaPanka

**Vibe-coded.** Dieser Dienst ist weitgehend von einem KI-Agenten geschrieben und vom
menschlichen Auftraggeber nur gelenkt und geprüft. Der Code tut, was er soll, aber er ist nicht
gehärtet.

> ## ⚠️ Nicht ins offene Internet stellen
>
> **Die Eingaben werden nicht geprüft.** Jedes hochgeladene Dokument geht ohne Sandbox und ohne
> Virenscan durch den Parser (docling) und den Renderer (Quarto); ein Quarto-Dokument kann
> Shortcodes, Rohtext-HTML und JavaScript in die erzeugte Seite bringen. Es gibt keine
> Ratenbegrenzung, keine Benutzerverwaltung (nur optionales HTTP Basic Auth), und jede fertige
> Website liegt unter `/jobs/<id>/` und ist für jeden abrufbar, der die Adresse kennt.
> **Betrieb nur im Intranet, hinter VPN (Tailscale, WireGuard) oder einem Login-Proxy.**

RankaPanka macht aus einem Word- oder PDF-Dokument, einer Quarto-Datei (`.qmd`) oder einer
Markdown-Datei (`.md`) eine **Quarto-Website mit Schreibanalyse**: docling zerlegt das Dokument,
Quarto rendert die Website, und die Erweiterung
[quarto-scientific-writing](https://github.com/lsbjordao/quarto-scientific-writing) markiert im
Browser lange Sätze, Passiv, Füllwörter und zeigt Kennzahlen je Absatz und Abschnitt.

![Startseite von RankaPanka](docs/screenshot-startseite.png)

## Danke — die Arbeit haben andere gemacht

RankaPanka ist Klebstoff. Alles, was hier wirklich nützlich ist, stammt von anderen:

- **[quarto-scientific-writing](https://github.com/lsbjordao/quarto-scientific-writing)** von
  **Lucas S. B. Jordão** — die gesamte Schreibanalyse im Browser: Markierungen im Text,
  Kennzahlen je Absatz und Abschnitt, Übersichtskarte, Suche, Fokus-Modus, Markdown-Bericht.
  Ohne diese Erweiterung wäre der Dienst sinnlos. Website und Demo:
  <https://lsbjordao.github.io/quarto-scientific-writing/>
- **[Quarto](https://quarto.org)** und das Quarto-Team — das Dokumentformat und der Renderer,
  der aus einer `.qmd`-Datei eine Website macht.
- **[docling](https://docling.ai)** (IBM Research) — das Zerlegen von DOCX und PDF in Markdown.
- Außerdem: FastAPI, uvicorn, uv, pypdf, python-multipart, PyYAML, compromise.js (NLP im
  Browser), docling-Reparatur für DOCX mit defekten Bild-Prüfsummen.

Die Erweiterung liegt unverändert unter `_extensions/lsbjordao/scientific-writing/`
(MIT-Lizenz, Copyright Lucas S. B. Jordão).

## Was es tut

1. **Hochladen** — `.docx`, `.pdf`, `.qmd`, `.md` oder `.markdown`.
2. **Zerlegen** — [docling](https://docling.ai) liest Überschriften, Absätze, Listen, Tabellen
   und Bilder und exportiert Markdown. Bei `.qmd` und `.md` entfällt dieser Schritt.
3. **Quarto-Dokument** — aus dem Markdown entsteht ein `.qmd` mit YAML-Kopf, der
   `scientific-writing` als Filter einträgt. Hochgeladene `.qmd`/`.md` behalten ihren Kopf;
   ergänzt werden nur `filters`, `title` (erste Überschrift, sonst Dateiname) und `lang`, falls
   sie fehlen. Gerendert wird immer HTML; `brand`, `bibliography` und `csl` auf nicht
   mitgelieferte Dateien fallen weg.
4. **Rendern** — `quarto render --no-execute` erzeugt die HTML-Website; Codeblöcke im Text werden
   als Text gezeigt, nicht ausgeführt.
5. **Ansehen** — die Seite wird unter `/jobs/<id>/` ausgeliefert; die Analyse läuft im Browser
   des Betrachters.

### Was die Analyse zeigt

- Markierungen im Text: lange Sätze, Passiv, Hedges, Nominalisierungen, Wiederholungen,
  Konnektoren, Füllwörter
- Notiz je Absatz: Wörter, Sätze, lexikalische Vielfalt, Passivdichte, Lesbarkeit
- Bilanz je Abschnitt: Punkte und Abdeckung der Themen
- Übersichtskarte mit Kennzahlen zu Sätzen, Absätzen, Lesbarkeit, Stil und Belegen
- Suche mit regulärem Ausdruck, Fokus-Modus, Bericht als Markdown zum Herunterladen
- Zweisprachig: Englisch und Portugiesisch (nach `lang` im Dokumentkopf)

### Oberfläche

Die Startseite folgt der Sprache des Browsers (`Accept-Language`): Englisch (Voreinstellung),
Deutsch, Französisch, Italienisch, Portugiesisch, Spanisch, Niederländisch, Schwedisch, Dänisch,
Norwegisch Bokmål, Finnisch, Isländisch. Die Analyse der Erweiterung bleibt Englisch und
Portugiesisch.

### Datenschutz

Die Analyse läuft im Browser des Betrachters. Für die NLP-Prüfungen (Entitäten, Themen,
Adverbien, Tempus) lädt die Erweiterung `compromise.js` standardmäßig von `cdn.jsdelivr.net`;
dabei geht die IP-Adresse an das CDN, der Text bleibt im Browser. Beschrieben im Abschnitt
[„Privacy & network“](https://github.com/lsbjordao/quarto-scientific-writing#privacy--network)
der Erweiterungs-README.

Hochgeladene Dateien und Ergebnisse liegen **im Container** (Schreibschicht, kein Volume) und
sind mit jedem Neu-Deploy weg. Die Frist von 24 Stunden räumt nur innerhalb eines laufenden
Containers auf.

## Schnellstart

Voraussetzungen: Docker, amd64-Plattform (Quarto-Release und PyTorch-CPU sind x86_64), mindestens
2 GB RAM, 1 Instanz.

```bash
docker build -t rankapanka:latest .
docker run --rm -p 8000:8000 --name rankapanka rankapanka:latest
# → http://localhost:8000/
```

Der erste Build lädt die docling-Modelle (Layout, TableFormer) ins Abbild und dauert einige
Minuten; der Container braucht danach kein Netz.

## Deployment

Anleitungen für Docker, Docker Compose, CapRover, Kubernetes und Docker-PaaS (Render, Railway,
Fly.io) stehen in **[docs/deployment.md](docs/deployment.md)**. Kurzfassung:

| Weg | Datei im Repo | Hinweis |
|---|---|---|
| Docker | `Dockerfile` | `docker build` + `docker run -p 8000:8000` |
| Docker Compose | `compose.yaml` | `docker compose up -d --build` |
| CapRover | `captain-definition` | App anlegen, Port 8000, Dockerfile-Deploy |
| Kubernetes | `deploy/kubernetes.yaml` | Deployment + Service, 1 Replikat, 2 GiB RAM |
| Render / Railway / Fly.io | `Dockerfile` | Port 8000, `/health`, ≥ 2 GB RAM |

Gemeinsam für alle Wege:

- **Port 8000**, Healthcheck `GET /health` → `{"status": "ok"}`
- **Genau eine Instanz** — die Auftragswarteschlange liegt im Prozessspeicher; mehrere Replikate
  würden sich nicht absprechen
- **Kein Volume nötig** — Daten sollen flüchtig sein
- **Amd64** — auf Apple Silicon mit `docker build --platform linux/amd64` bauen

## Konfiguration

Alle Einstellungen kommen aus Umgebungsvariablen:

| Variable | Voreinstellung | Bedeutung |
|---|---|---|
| `RANKAPANKA_MAX_UPLOAD_MB` | `20` | größte erlaubte Datei in MB |
| `RANKAPANKA_MAX_PAGES` | `100` | höchste Seitenzahl bei PDF |
| `RANKAPANKA_RETENTION_HOURS` | `24` | Aufbewahrung der Aufträge in Stunden |
| `RANKAPANKA_LANG` | `en-US` | Sprache für erzeugte `.qmd`-Köpfe |
| `RANKAPANKA_DATA_DIR` | `/data` (im Abbild) | Ablage der Aufträge (`jobs/<id>/`) |
| `RANKAPANKA_BASIC_AUTH_USER` | leer | Benutzer für HTTP Basic Auth |
| `RANKAPANKA_BASIC_AUTH_PASSWORD` | leer | Passwort für HTTP Basic Auth |

Sind Benutzer und Passwort gesetzt, verlangt der Dienst für alles außer `/health` HTTP Basic
Auth. Ohne die beiden Variablen ist alles offen — siehe Warnung oben.

## Entwicklung

```bash
uv sync                        # Python 3.12, docling, FastAPI …
make check                     # ruff + pytest
uv run uvicorn --factory rankapanka.app:create_app --port 8000
```

Tests brauchen Quarto im `PATH` (`quarto --version`); die Fixtures liegen unter `tests/fixtures/`.
`make lint` und `make test` laufen einzeln.

Aufbau:

| Pfad | Inhalt |
|---|---|
| `rankapanka/app.py` | FastAPI: Startseite, Upload, Auftragsstatus, Auslieferung |
| `rankapanka/worker.py` | Hintergrundthread: docling → `.qmd` → Quarto |
| `rankapanka/convert.py`, `docx_repair.py` | docling-Aufruf, Reparatur defekter DOCX-Zip-Einträge |
| `rankapanka/qmd.py` | `.qmd`-Kopf bauen (docling-Ergebnis und hochgeladene `.qmd`/`.md`) |
| `rankapanka/render.py` | `quarto render --no-execute`, `_extensions` verlinken |
| `rankapanka/startseite.py` | HTML-Vorlage und Texte in zwölf Sprachen |
| `rankapanka/jobs.py`, `config.py` | Auftragsablage, Einstellungen |
| `_extensions/lsbjordao/scientific-writing/` | die Erweiterung (unverändert) |
| `tests/` | pytest, inklusive Fixtures `beispiel.docx`/`beispiel.pdf` |

## Grenzen

- Kein Virenscan, keine Sandbox, keine Ratenbegrenzung, keine Benutzerverwaltung.
- Die Analyse kennt Englisch und Portugiesisch; andere Sprachen werden nicht bewertet.
- Hochgeladen werden einzelne Dateien; Bilder, Literaturdateien (`ref.bib`) oder `_brand.yml`,
  auf die ein `.qmd`/`.md` verweist, fehlen und werden ignoriert.
- Eine Instanz, eine Warteschlange im Speicher; nach einem Neustart beginnt alles von vorn.
- Kein LLM im Spiel: die Umwandlung ist deterministisch.

## Lizenz

MIT — siehe [LICENSE](LICENSE). Die eingebundene Erweiterung
`quarto-scientific-writing` steht unter MIT-Lizenz (Lucas S. B. Jordão).
