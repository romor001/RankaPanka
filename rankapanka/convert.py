"""Dokument mit docling zerlegen und als Markdown mit Bilddateien ausgeben."""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from docling.datamodel.base_models import ConversionStatus, InputFormat
from docling.datamodel.pipeline_options import PdfPipelineOptions
from docling.document_converter import DocumentConverter, PdfFormatOption
from docling.exceptions import ConversionError as DoclingConversionError
from docling_core.types.doc.base import ImageRefMode

from rankapanka.docx_repair import docx_bereitstellen

PICTURES_DIRNAME = "pictures"
REPARIERT_NAME = "_repariert.docx"
_HEADING = re.compile(r"^#{1,6}\s+(.+?)\s*$", re.MULTILINE)


class ConversionError(Exception):
    """docling konnte das Dokument nicht zerlegen."""


@dataclass(frozen=True)
class Conversion:
    """Ergebnis der Zerlegung: Markdown, Titel (erste Überschrift), Bilddateien."""

    markdown: str
    title: str | None
    pictures: tuple[Path, ...]


def first_heading(markdown: str) -> str | None:
    """Text der ersten Überschrift im Markdown, sonst ``None``."""
    match = _HEADING.search(markdown)
    return match.group(1) if match else None


@lru_cache(maxsize=1)
def _converter() -> DocumentConverter:
    """Standard-Pipeline; OCR aus (digitale PDFs haben einen Textlayer)."""
    options = PdfPipelineOptions()
    options.do_ocr = False
    return DocumentConverter(
        format_options={InputFormat.PDF: PdfFormatOption(pipeline_options=options)}
    )


def convert_document(source: Path, output_dir: Path) -> Conversion:
    """Zerlegt ``source`` und legt Bilddateien unter ``output_dir/pictures`` ab."""
    source = Path(source)
    output_dir = Path(output_dir)
    pictures_dir = output_dir / PICTURES_DIRNAME

    if not source.is_file():
        raise ConversionError(f"Datei nicht gefunden: {source}")

    quelle = source
    repariert = output_dir / REPARIERT_NAME
    if source.suffix.lower() == ".docx":
        output_dir.mkdir(parents=True, exist_ok=True)
        quelle = docx_bereitstellen(source, repariert)

    try:
        result = _converter().convert(str(quelle))
    except DoclingConversionError as exc:
        meldung = str(exc)
        if "MsWordDocumentBackend could not load" in meldung:
            meldung += " (das Word-Dokument ist beschädigt oder kein gültiges .docx)"
        raise ConversionError(meldung) from exc
    finally:
        if quelle != source and repariert.exists():
            repariert.unlink()

    if result.status == ConversionStatus.FAILURE:
        details = "; ".join(str(e) for e in (result.errors or [])) or "unbekannter Fehler"
        raise ConversionError(f"docling konnte {source.name} nicht zerlegen: {details}")

    pictures_dir.mkdir(parents=True, exist_ok=True)
    markdown = result.document.export_to_markdown(
        image_mode=ImageRefMode.REFERENCED,
        image_dir=pictures_dir,
        image_uri_prefix=PICTURES_DIRNAME + "/",
    )
    pictures = tuple(sorted(pictures_dir.glob("*")))
    return Conversion(markdown=markdown, title=first_heading(markdown), pictures=pictures)
