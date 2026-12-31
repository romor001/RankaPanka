# RankaPanka

**Vibe-coded.** This service was written mostly by an AI agent and only directed and reviewed by
a human. It does what it is meant to do, but it is not hardened.

> ## ⚠️ Do not expose this to the open internet
>
> **The input is not validated.** Every uploaded document goes through the parser (docling) and
> the renderer (Quarto) without a sandbox and without a virus scan; a Quarto document can pull
> shortcodes, raw HTML and JavaScript into the generated page. There is no rate limiting, no user
> management (only optional HTTP Basic Auth), and every finished website sits at `/jobs/<id>/`
> and can be opened by anyone who knows the address. **Run it only on an intranet, behind a VPN
> (Tailscale, WireGuard) or a login proxy.**

RankaPanka turns a Word or PDF document, a Quarto file (`.qmd`) or a Markdown file (`.md`) into a
**Quarto website with writing analysis**: docling splits the document, Quarto renders the website,
and the [quarto-scientific-writing](https://github.com/lsbjordao/quarto-scientific-writing)
extension marks long sentences, passive voice and filler words in the browser and shows metrics
per paragraph and section.

![RankaPanka start page](docs/screenshot.png)

## Thanks — other people did the work

RankaPanka is just glue. Everything that is actually useful here comes from others:

- **[quarto-scientific-writing](https://github.com/lsbjordao/quarto-scientific-writing)** by
  **Lucas S. B. Jordão** — the whole writing analysis in the browser: marks in the text, metrics
  per paragraph and section, overview card, search, focus mode, Markdown report. Without this
  extension the service would be pointless. Website and demo:
  <https://lsbjordao.github.io/quarto-scientific-writing/>
- **[Quarto](https://quarto.org)** and the Quarto team — the document format and the renderer
  that turns a `.qmd` file into a website.
- **[docling](https://docling.ai)** (IBM Research) — splitting DOCX and PDF into Markdown.
- Plus: FastAPI, uvicorn, uv, pypdf, python-multipart, PyYAML, compromise.js (NLP in the
  browser), docling repair for DOCX files with broken image checksums.

The extension sits unchanged under `_extensions/lsbjordao/scientific-writing/` (MIT licence,
copyright Lucas S. B. Jordão).

## What it does

1. **Upload** — `.docx`, `.pdf`, `.qmd`, `.md` or `.markdown`.
2. **Split** — [docling](https://docling.ai) reads headings, paragraphs, lists, tables and images
   and exports Markdown. For `.qmd` and `.md` this step is skipped.
3. **Quarto document** — the Markdown becomes a `.qmd` with a YAML header that adds
   `scientific-writing` as a filter. Uploaded `.qmd`/`.md` files keep their header; only
   `filters`, `title` (first heading, otherwise the file name) and `lang` are added if missing.
   Output is always HTML; `brand`, `bibliography` and `csl` pointing to files that were not
   uploaded are dropped.
4. **Render** — `quarto render --no-execute` builds the HTML website; code blocks in the text
   are shown as text, not executed.
5. **View** — the page is served at `/jobs/<id>/`; the analysis runs in the reader's browser.

### What the analysis shows

- Marks in the text: long sentences, passive voice, hedges, nominalisations, repetition,
  connectors, filler words
- Note per paragraph: words, sentences, lexical diversity, passive density, readability
- Section summary: score and topic coverage
- Overview card with metrics for sentences, paragraphs, readability, style and evidence
- Search with regular expressions, focus mode, report as a downloadable Markdown file
- Bilingual: English and Portuguese (from `lang` in the document header)

### Interface

The start page follows the browser language (`Accept-Language`): English (default), German,
French, Italian, Portuguese, Spanish, Dutch, Swedish, Danish, Norwegian Bokmål, Finnish,
Icelandic. The analysis itself stays English and Portuguese.

### Privacy

The analysis runs in the reader's browser. For the NLP checks (entities, topics, adverbs, tense)
the extension loads `compromise.js` from `cdn.jsdelivr.net` by default; the IP address goes to
the CDN, the text stays in the browser. Described in the
["Privacy & network"](https://github.com/lsbjordao/quarto-scientific-writing#privacy--network)
section of the extension README.

Uploaded files and results live **in the container** (writable layer, no volume) and are gone
with every redeploy. The 24-hour retention only cleans up within a running container.

## Quick start

Requirements: Docker, amd64 platform (the Quarto release and PyTorch CPU wheels are x86_64), at
least 2 GB RAM, one instance.

```bash
docker build -t rankapanka:latest .
docker run --rm -p 8000:8000 --name rankapanka rankapanka:latest
# → http://localhost:8000/
```

The first build pulls the docling models (layout, TableFormer) into the image and takes a few
minutes; afterwards the container needs no network.

## Deployment

Instructions for Docker, Docker Compose, CapRover, Kubernetes and Docker PaaS (Render, Railway,
Fly.io) are in **[docs/deployment.md](docs/deployment.md)** (currently in German). In short:

| Route | File in repo | Note |
|---|---|---|
| Docker | `Dockerfile` | `docker build` + `docker run -p 8000:8000` |
| Docker Compose | `compose.yaml` | `docker compose up -d --build` |
| CapRover | `captain-definition` | Create app, port 8000, deploy Dockerfile |
| Kubernetes | `deploy/kubernetes.yaml` | Deployment + Service, 1 replica, 2 GiB RAM |
| Render / Railway / Fly.io | `Dockerfile` | Port 8000, `/health`, ≥ 2 GB RAM |

Common to all routes:

- **Port 8000**, health check `GET /health` → `{"status": "ok"}`
- **Exactly one instance** — the job queue lives in process memory; several replicas would not
  coordinate
- **No volume needed** — data is meant to be ephemeral
- **amd64** — on Apple Silicon build with `docker build --platform linux/amd64`

## Configuration

All settings come from environment variables:

| Variable | Default | Meaning |
|---|---|---|
| `RANKAPANKA_MAX_UPLOAD_MB` | `20` | largest allowed file in MB |
| `RANKAPANKA_MAX_PAGES` | `100` | maximum page count for PDF |
| `RANKAPANKA_RETENTION_HOURS` | `24` | job retention in hours |
| `RANKAPANKA_LANG` | `en-US` | language for generated `.qmd` headers |
| `RANKAPANKA_DATA_DIR` | `/data` (in the image) | job storage (`jobs/<id>/`) |
| `RANKAPANKA_BASIC_AUTH_USER` | empty | user for HTTP Basic Auth |
| `RANKAPANKA_BASIC_AUTH_PASSWORD` | empty | password for HTTP Basic Auth |

If user and password are set, the service requires HTTP Basic Auth for everything except
`/health`. Without the two variables everything is open — see the warning above.

## Development

```bash
uv sync                        # Python 3.12, docling, FastAPI …
make check                     # ruff + pytest
uv run uvicorn --factory rankapanka.app:create_app --port 8000
```

Tests need Quarto in `PATH` (`quarto --version`); fixtures live under `tests/fixtures/`.
`make lint` and `make test` run separately.

Layout:

| Path | Content |
|---|---|
| `rankapanka/app.py` | FastAPI: start page, upload, job status, delivery |
| `rankapanka/worker.py` | Background thread: docling → `.qmd` → Quarto |
| `rankapanka/convert.py`, `docx_repair.py` | docling call, repair of broken DOCX zip entries |
| `rankapanka/qmd.py` | builds the `.qmd` header (docling output and uploaded `.qmd`/`.md`) |
| `rankapanka/render.py` | `quarto render --no-execute`, links `_extensions` |
| `rankapanka/startseite.py` | HTML template and texts in twelve languages |
| `rankapanka/jobs.py`, `config.py` | job storage, settings |
| `_extensions/lsbjordao/scientific-writing/` | the extension (unchanged) |
| `tests/` | pytest, incl. fixtures `beispiel.docx`/`beispiel.pdf` |

## Limits

- No virus scan, no sandbox, no rate limiting, no user management.
- The analysis knows English and Portuguese; other languages are not assessed.
- Uploads are single files; images, bibliography files (`ref.bib`) or `_brand.yml` that a
  `.qmd`/`.md` refers to are missing and get ignored.
- One instance, one in-memory queue; after a restart everything starts over.
- No LLM involved: the conversion is deterministic.

## Licence

MIT — see [LICENSE](LICENSE). The bundled `quarto-scientific-writing` extension is MIT-licensed
(Lucas S. B. Jordão).
