"""DOCX-Archive mit falschen ZIP-Prüfsummen reparieren.

Manche Werkzeuge schreiben Einträge im DOCX (meist Bilder) mit CRC 0. Python liest so ein
Archiv nicht mehr (``BadZipFile: Bad CRC-32``), docling scheitert dann mit
„MsWordDocumentBackend could not load document with hash …". Die Inhalte sind in Ordnung;
wir lesen sie ohne Prüfsummenkontrolle und schreiben ein Archiv mit korrekten Prüfsummen.
"""

from __future__ import annotations

import struct
import zipfile
import zlib
from pathlib import Path

_LOCAL_HEADER = struct.Struct("<4s5H3L2H")
_KENNUNG = b"PK\x03\x04"


class RepairError(Exception):
    """Das Archiv ließ sich nicht reparieren."""


def _roh_lesen(quelle: Path, info: zipfile.ZipInfo) -> bytes:
    """Liest die komprimierten Daten eines Eintrags am Prüfsummen-Check vorbei."""
    with open(quelle, "rb") as f:
        f.seek(info.header_offset)
        kopf = f.read(_LOCAL_HEADER.size)
        signatur, _ver, _flags, methode, _t, _d, _crc, csize, _usize, nlen, elen = (
            _LOCAL_HEADER.unpack(kopf)
        )
        if signatur != _KENNUNG:
            raise RepairError(f"kein lokaler ZIP-Kopf bei {info.filename}")
        f.seek(info.header_offset + _LOCAL_HEADER.size + nlen + elen)
        roh = f.read(csize)
    if methode == zipfile.ZIP_STORED:
        return roh
    if methode == zipfile.ZIP_DEFLATED:
        return zlib.decompress(roh, -15)
    raise RepairError(f"Methode {methode} wird nicht unterstützt ({info.filename})")


def repariere_docx(quelle: Path, ziel: Path) -> Path:
    """Schreibt ``quelle`` mit korrekten Prüfsummen nach ``ziel``."""
    quelle, ziel = Path(quelle), Path(ziel)
    try:
        with zipfile.ZipFile(quelle) as alt, zipfile.ZipFile(
            ziel, "w", zipfile.ZIP_DEFLATED
        ) as neu:
            for info in alt.infolist():
                try:
                    daten = alt.read(info)
                except zipfile.BadZipFile:
                    daten = _roh_lesen(quelle, info)
                neu.writestr(info.filename, daten)
    except (zipfile.BadZipFile, zlib.error, OSError) as exc:
        raise RepairError(f"DOCX nicht reparierbar: {exc}") from exc
    return ziel


def docx_bereitstellen(quelle: Path, repariert: Path) -> Path:
    """Gibt ``quelle`` zurück, wenn die Prüfsummen stimmen, sonst eine reparierte Kopie."""
    quelle = Path(quelle)
    try:
        with zipfile.ZipFile(quelle) as zf:
            if zf.testzip() is None:
                return quelle
    except zipfile.BadZipFile:
        return quelle  # kein Archiv: das ist kein Prüfsummenproblem, docling meldet es

    if repariert.exists():
        repariert.unlink()
    return repariere_docx(quelle, repariert)
