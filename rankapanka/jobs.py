"""Aufträge (Jobs): Ablage unter ``data/jobs/<id>/`` mit ``job.json``.

Jeder Auftrag hat einen eigenen Ordner:

    upload.<ext>   hochgeladene Datei
    markdown.md    docling-Ergebnis
    pictures/      Bilder aus dem Dokument
    index.qmd      Quarto-Dokument
    _site/         gerenderte Website
    job.json       Zustand, Zeiten, Fehler
"""

from __future__ import annotations

import json
import os
import re
import secrets
import shutil
from dataclasses import asdict, dataclass
from datetime import UTC, datetime, timedelta
from pathlib import Path

JOB_ID_PATTERN = re.compile(r"^[0-9a-f]{12}$")


def now() -> str:
    """Aktuelle Zeit als ISO-8601-Text in UTC."""
    return datetime.now(UTC).isoformat(timespec="seconds")


@dataclass
class Job:
    id: str
    state: str
    filename: str
    created_at: str
    started_at: str | None = None
    finished_at: str | None = None
    title: str | None = None
    error: str | None = None

    @property
    def site_url(self) -> str:
        return f"/jobs/{self.id}/"

    def public(self) -> dict:
        """Antwort für die API: Zustand, bei ``done`` der Link, bei ``failed`` der Fehler."""
        data: dict = {
            "id": self.id,
            "state": self.state,
            "filename": self.filename,
            "created_at": self.created_at,
        }
        if self.title:
            data["title"] = self.title
        if self.finished_at:
            data["finished_at"] = self.finished_at
        if self.state == "done":
            data["site_url"] = self.site_url
        if self.state == "failed":
            data["error"] = self.error or "unbekannter Fehler"
        return data


class JobStore:
    """Liest und schreibt Aufträge in ``<data_dir>/jobs``."""

    def __init__(self, data_dir: Path):
        self.data_dir = Path(data_dir)
        self.jobs_dir = self.data_dir / "jobs"
        self.jobs_dir.mkdir(parents=True, exist_ok=True)

    def job_dir(self, job_id: str) -> Path:
        return self.jobs_dir / job_id

    def create(self, filename: str, content: bytes, suffix: str) -> Job:
        """Legt einen neuen Auftrag im Zustand ``queued`` an und speichert die Datei."""
        job_id = secrets.token_hex(6)
        job = Job(id=job_id, state="queued", filename=filename, created_at=now())
        ordner = self.job_dir(job_id)
        ordner.mkdir(parents=True, exist_ok=False)
        (ordner / f"upload{suffix}").write_bytes(content)
        self.save(job)
        return job

    def save(self, job: Job) -> None:
        ziel = self.job_dir(job.id) / "job.json"
        tmp = ziel.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(asdict(job), ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, ziel)

    def load(self, job_id: str) -> Job | None:
        if not JOB_ID_PATTERN.match(job_id):
            return None
        pfad = self.job_dir(job_id) / "job.json"
        if not pfad.is_file():
            return None
        try:
            daten = json.loads(pfad.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            return None
        return Job(**daten)

    def update(self, job_id: str, **changes) -> Job | None:
        job = self.load(job_id)
        if job is None:
            return None
        for schluessel, wert in changes.items():
            setattr(job, schluessel, wert)
        self.save(job)
        return job

    def delete(self, job_id: str) -> None:
        if JOB_ID_PATTERN.match(job_id):
            shutil.rmtree(self.job_dir(job_id), ignore_errors=True)

    def list(self) -> list[Job]:
        auftraege = []
        for ordner in sorted(self.jobs_dir.iterdir()):
            if ordner.is_dir():
                job = self.load(ordner.name)
                if job is not None:
                    auftraege.append(job)
        return auftraege


def cleanup_expired(
    store: JobStore, retention_hours: int, *, jetzt: datetime | None = None
) -> list[str]:
    """Löscht Aufträge, die älter als ``retention_hours`` sind; gibt die gelöschten IDs zurück."""
    jetzt = jetzt or datetime.now(UTC)
    grenze = jetzt - timedelta(hours=retention_hours)
    geloescht = []
    for job in store.list():
        try:
            angelegt = datetime.fromisoformat(job.created_at)
        except ValueError:
            continue
        if angelegt < grenze:
            store.delete(job.id)
            geloescht.append(job.id)
    return geloescht
