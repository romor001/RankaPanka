"""Ein Worker: arbeitet die Aufträge nacheinander ab (docling → .qmd → Quarto).

Ein hochgeladenes ``.qmd`` oder ``.md`` überspringt docling und geht direkt in den Renderlauf.
"""

from __future__ import annotations

import queue
import threading
from pathlib import Path

from rankapanka.config import Settings
from rankapanka.convert import ConversionError, convert_document
from rankapanka.jobs import JobStore, cleanup_expired, now
from rankapanka.qmd import QmdError, build_qmd, build_qmd_from_document
from rankapanka.render import DEFAULT_EXTENSIONS_DIR, RenderError, rendern

CLEANUP_INTERVAL_S = 300.0


TEXT_TYPEN = (".qmd", ".md", ".markdown")


def _index_qmd_bauen(quelle: Path, ordner: Path, settings: Settings) -> str | None:
    """Legt ``ordner/index.qmd`` an und gibt den Titel zurück (docling nur für .docx/.pdf)."""
    if quelle.suffix.lower() in TEXT_TYPEN:
        try:
            text = quelle.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            raise QmdError("Die Textdatei ist nicht UTF-8-kodiert") from exc
        vorbereitet = build_qmd_from_document(
            text,
            fallback_title=quelle.stem,
            lang=settings.lang,
            vorhanden={datei.name for datei in ordner.iterdir()},
            tolerant=quelle.suffix.lower() != ".qmd",
        )
        (ordner / "index.qmd").write_text(vorbereitet.qmd, encoding="utf-8")
        return vorbereitet.title

    conversion = convert_document(quelle, ordner)
    (ordner / "markdown.md").write_text(conversion.markdown, encoding="utf-8")
    qmd = build_qmd(conversion.markdown, fallback_title=quelle.stem, lang=settings.lang)
    (ordner / "index.qmd").write_text(qmd, encoding="utf-8")
    return conversion.title


def run_job(
    store: JobStore,
    job_id: str,
    settings: Settings,
    extensions_dir: Path = DEFAULT_EXTENSIONS_DIR,
) -> None:
    """Ein Auftrag: zerlegen (außer bei .qmd), ``.qmd`` bauen, rendern; Zustand in ``job.json``."""
    job = store.load(job_id)
    if job is None:
        return
    store.update(job_id, state="running", started_at=now(), error=None)
    ordner = store.job_dir(job_id)
    uploads = sorted(ordner.glob("upload.*"))
    if not uploads:
        store.update(job_id, state="failed", error="Upload fehlt", finished_at=now())
        return
    quelle = uploads[0]
    try:
        titel = _index_qmd_bauen(quelle, ordner, settings)
        rendern(ordner, extensions_dir=extensions_dir)
    except (ConversionError, QmdError, RenderError) as exc:
        store.update(job_id, state="failed", error=str(exc), finished_at=now())
        return
    except Exception as exc:  # noqa: BLE001 - jeder Fehler soll am Auftrag stehen
        store.update(job_id, state="failed", error=f"unerwarteter Fehler: {exc}", finished_at=now())
        return
    store.update(job_id, state="done", title=titel, finished_at=now())


class Worker:
    """Ein Hintergrundthread, eine Warteschlange; räumt zwischendurch abgelaufene Aufträge auf."""

    def __init__(
        self,
        store: JobStore,
        settings: Settings,
        extensions_dir: Path = DEFAULT_EXTENSIONS_DIR,
    ):
        self.store = store
        self.settings = settings
        self.extensions_dir = Path(extensions_dir)
        self._queue: queue.Queue[str | None] = queue.Queue()
        self._thread: threading.Thread | None = None

    def start(self) -> None:
        if self._thread is not None and self._thread.is_alive():
            return
        self._thread = threading.Thread(target=self._loop, name="rankapanka-worker", daemon=True)
        self._thread.start()

    def stop(self) -> None:
        self._queue.put(None)
        if self._thread is not None:
            self._thread.join(timeout=15)
            self._thread = None

    def submit(self, job_id: str) -> None:
        self._queue.put(job_id)

    def requeue_open(self) -> int:
        """Nach einem Neustart: offene Aufträge wieder in die Warteschlange."""
        anzahl = 0
        for job in self.store.list():
            if job.state in ("queued", "running"):
                if job.state == "running":
                    self.store.update(job.id, state="queued")
                self.submit(job.id)
                anzahl += 1
        return anzahl

    def cleanup(self) -> list[str]:
        return cleanup_expired(self.store, self.settings.retention_hours)

    def process(self, job_id: str) -> None:
        run_job(self.store, job_id, self.settings, self.extensions_dir)

    def _loop(self) -> None:
        while True:
            try:
                job_id = self._queue.get(timeout=CLEANUP_INTERVAL_S)
            except queue.Empty:
                self.cleanup()
                continue
            if job_id is None:
                break
            try:
                self.process(job_id)
            finally:
                self.cleanup()
