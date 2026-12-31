"""Konfiguration des Dienstes aus Umgebungsvariablen."""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path

MB = 1024 * 1024


@dataclass(frozen=True)
class Settings:
    """Grenzen und Sprache des Dienstes (Voreinstellungen; per Umgebung überschreibbar)."""

    max_upload_mb: int = 20
    max_pages: int = 100
    retention_hours: int = 24
    lang: str = "en-US"
    data_dir: Path = Path("data")
    basic_auth_user: str = ""
    basic_auth_password: str = field(default="", repr=False)

    @property
    def max_upload_bytes(self) -> int:
        return self.max_upload_mb * MB

    @property
    def basic_auth_enabled(self) -> bool:
        """Zugangsschutz nur, wenn Benutzer und Passwort gesetzt sind."""
        return bool(self.basic_auth_user and self.basic_auth_password)


def load_settings(env: Mapping[str, str] | None = None) -> Settings:
    """Liest die Einstellungen aus ``env`` (Voreinstellung: ``os.environ``)."""
    source = os.environ if env is None else env
    defaults = Settings()
    return Settings(
        max_upload_mb=int(source.get("RANKAPANKA_MAX_UPLOAD_MB", defaults.max_upload_mb)),
        max_pages=int(source.get("RANKAPANKA_MAX_PAGES", defaults.max_pages)),
        retention_hours=int(source.get("RANKAPANKA_RETENTION_HOURS", defaults.retention_hours)),
        lang=source.get("RANKAPANKA_LANG", defaults.lang),
        data_dir=Path(source.get("RANKAPANKA_DATA_DIR", str(defaults.data_dir))),
        basic_auth_user=source.get("RANKAPANKA_BASIC_AUTH_USER", defaults.basic_auth_user),
        basic_auth_password=source.get(
            "RANKAPANKA_BASIC_AUTH_PASSWORD", defaults.basic_auth_password
        ),
    )
