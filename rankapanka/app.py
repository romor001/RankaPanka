"""FastAPI-Anwendung für RankaPanka."""

from __future__ import annotations

import base64
import io
import secrets
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, File, HTTPException, Request, UploadFile
from fastapi.responses import FileResponse, HTMLResponse, Response
from pypdf import PdfReader

from rankapanka.config import Settings, load_settings
from rankapanka.jobs import JobStore
from rankapanka.render import DEFAULT_EXTENSIONS_DIR
from rankapanka.startseite import seiten_html, sprache_waehlen
from rankapanka.worker import Worker

ERLAUBTE_TYPEN = (".docx", ".pdf", ".qmd", ".md", ".markdown")
TEXT_TYPEN = (".qmd", ".md", ".markdown")
LESE_BLOCK = 1024 * 1024
OFFENE_PFADE = ("/health",)


def _basic_auth_ok(kopf: str, settings: Settings) -> bool:
    """Prüft den ``Authorization``-Kopf gegen Benutzer und Passwort (zeitkonstant)."""
    if not kopf.startswith("Basic "):
        return False
    try:
        name, trenner, passwort = base64.b64decode(kopf[6:]).decode("utf-8").partition(":")
    except (ValueError, UnicodeDecodeError):
        return False
    if not trenner:
        return False
    return secrets.compare_digest(
        name.encode(), settings.basic_auth_user.encode()
    ) and secrets.compare_digest(passwort.encode(), settings.basic_auth_password.encode())

def upload_page(settings: Settings, accept_language: str | None = None) -> str:
    """HTML der Startseite in der Sprache des Browsers (ohne Angabe: Englisch)."""
    return seiten_html(settings, sprache_waehlen(accept_language))


def create_app(
    settings: Settings | None = None,
    extensions_dir: Path | None = None,
) -> FastAPI:
    """Baut die Anwendung; Einstellungen kommen aus der Umgebung, wenn nicht übergeben."""
    settings = settings or load_settings()
    store = JobStore(settings.data_dir)
    worker = Worker(store, settings, extensions_dir or DEFAULT_EXTENSIONS_DIR)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        worker.start()
        worker.requeue_open()
        yield
        worker.stop()

    app = FastAPI(title="RankaPanka", lifespan=lifespan)
    app.state.settings = settings
    app.state.store = store
    app.state.worker = worker

    if settings.basic_auth_enabled:

        @app.middleware("http")
        async def zugangsschutz(request: Request, call_next):
            if request.url.path not in OFFENE_PFADE and not _basic_auth_ok(
                request.headers.get("authorization", ""), settings
            ):
                return Response(
                    status_code=401,
                    headers={"WWW-Authenticate": 'Basic realm="RankaPanka", charset="UTF-8"'},
                    content="Zugang geschützt",
                )
            return await call_next(request)

    @app.get("/health")
    def health() -> dict:
        return {"status": "ok"}

    @app.get("/", response_class=HTMLResponse)
    def startseite(request: Request) -> HTMLResponse:
        lang = sprache_waehlen(request.headers.get("accept-language"))
        return HTMLResponse(
            seiten_html(settings, lang),
            headers={"Content-Language": lang, "Vary": "Accept-Language"},
        )

    @app.post("/api/jobs", status_code=201)
    async def upload(datei: UploadFile = File(..., alias="file")) -> dict:
        name = datei.filename or "unbenannt"
        suffix = Path(name).suffix.lower()
        if suffix not in ERLAUBTE_TYPEN:
            raise HTTPException(
                status_code=415,
                detail=(
                    f"Dateityp {suffix or '(ohne)'} nicht erlaubt; "
                    "erlaubt sind .docx, .pdf, .qmd und .md"
                ),
            )
        inhalt = bytearray()
        while True:
            block = await datei.read(LESE_BLOCK)
            if not block:
                break
            inhalt.extend(block)
            if len(inhalt) > settings.max_upload_bytes:
                raise HTTPException(
                    status_code=413,
                    detail=f"Die Datei ist größer als {settings.max_upload_mb} MB.",
                )
        if not inhalt:
            raise HTTPException(status_code=400, detail="Die Datei ist leer.")
        if suffix in TEXT_TYPEN:
            try:
                inhalt.decode("utf-8")
            except UnicodeDecodeError as exc:
                raise HTTPException(
                    status_code=400, detail="Die Datei ist nicht UTF-8-kodiert."
                ) from exc
        if suffix == ".pdf":
            try:
                seiten = len(PdfReader(io.BytesIO(inhalt)).pages)
            except Exception as exc:  # noqa: BLE001 - kaputtes PDF ist ein Eingabefehler
                raise HTTPException(status_code=400, detail=f"PDF nicht lesbar: {exc}") from exc
            if seiten > settings.max_pages:
                raise HTTPException(
                    status_code=400,
                    detail=f"PDF hat {seiten} Seiten; erlaubt sind höchstens {settings.max_pages}.",
                )
        job = store.create(name, bytes(inhalt), suffix)
        worker.submit(job.id)
        antwort = job.public()
        antwort["status_url"] = f"/api/jobs/{job.id}"
        return antwort

    @app.get("/api/jobs/{job_id}")
    def get_job(job_id: str) -> dict:
        job = store.load(job_id)
        if job is None:
            raise HTTPException(status_code=404, detail="Auftrag nicht gefunden")
        return job.public()

    def site_datei(job_id: str, rel: str) -> Path:
        job = store.load(job_id)
        if job is None or job.state != "done":
            raise HTTPException(status_code=404, detail="Website nicht gefunden")
        site = (store.job_dir(job_id) / "_site").resolve()
        ziel = (site / rel).resolve()
        if not ziel.is_relative_to(site) or not ziel.is_file():
            raise HTTPException(status_code=404, detail="Datei nicht gefunden")
        return ziel

    @app.get("/jobs/{job_id}/")
    def site_index(job_id: str) -> FileResponse:
        return FileResponse(site_datei(job_id, "index.html"))

    @app.get("/jobs/{job_id}/{pfad:path}")
    def site_datei_route(job_id: str, pfad: str) -> FileResponse:
        return FileResponse(site_datei(job_id, pfad))

    return app
