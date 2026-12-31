"""Website mit Quarto rendern."""

from __future__ import annotations

import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

DEFAULT_EXTENSIONS_DIR = Path(__file__).resolve().parent.parent / "_extensions"
SITE_DIRNAME = "_site"
DEFAULT_TIMEOUT_S = 600
MAX_MELDUNG = 2000


class RenderError(Exception):
    """Quarto konnte das Dokument nicht rendern."""


@dataclass(frozen=True)
class RenderResult:
    site_dir: Path
    index: Path


def link_extensions(workdir: Path, extensions_dir: Path = DEFAULT_EXTENSIONS_DIR) -> Path:
    """Verlinkt die Erweiterung in den Arbeitsordner, damit Quarto den Filter findet."""
    extensions_dir = Path(extensions_dir).resolve()
    ziel = Path(workdir) / "_extensions"
    if ziel.is_symlink() or ziel.exists():
        return ziel
    ziel.symlink_to(extensions_dir, target_is_directory=True)
    return ziel


def rendern(
    workdir: Path,
    *,
    extensions_dir: Path = DEFAULT_EXTENSIONS_DIR,
    quarto: str = "quarto",
    timeout_s: int = DEFAULT_TIMEOUT_S,
) -> RenderResult:
    """Rendert ``workdir/index.qmd`` nach ``workdir/_site`` (ohne Codeausführung)."""
    workdir = Path(workdir)
    qmd = workdir / "index.qmd"
    if not qmd.is_file():
        raise RenderError(f"{qmd} fehlt")
    link_extensions(workdir, extensions_dir)

    site_dir = workdir / SITE_DIRNAME
    if site_dir.is_dir():
        shutil.rmtree(site_dir)  # frisches Ausgabeverzeichnis je Lauf

    cmd = [quarto, "render", "index.qmd", "--no-execute", "--output-dir", SITE_DIRNAME]
    try:
        proc = subprocess.run(cmd, cwd=workdir, capture_output=True, text=True, timeout=timeout_s)
    except FileNotFoundError as exc:
        raise RenderError("quarto ist nicht installiert (nicht im PATH)") from exc
    except subprocess.TimeoutExpired as exc:
        raise RenderError(f"quarto render überschritt {timeout_s} s") from exc

    if proc.returncode != 0:
        meldung = (proc.stderr or proc.stdout or "").strip()
        raise RenderError(
            f"quarto render scheiterte (Code {proc.returncode}): {meldung[-MAX_MELDUNG:]}"
        )
    index = site_dir / "index.html"
    if not index.is_file():
        raise RenderError("quarto render lief durch, aber _site/index.html fehlt")
    return RenderResult(site_dir=site_dir, index=index)
