"""Erzeugt die Fixture-Dokumente für die Tests.

Aufruf: ``uv run python tests/fixtures/make_fixtures.py``

Die erzeugten Dateien liegen neben diesem Skript:
- ``beispiel.docx`` — Überschrift, Absatz, Aufzählung, Tabelle, Bild
- ``beispiel.pdf`` — dasselbe als PDF
- ``kaputt.pdf`` — absichtlich kein gültiges PDF
"""

from __future__ import annotations

from pathlib import Path

from docx import Document
from docx.shared import Inches
from PIL import Image as PILImage
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table

HERE = Path(__file__).parent
BILD = HERE / "bild.png"

TEXT_ABSATZ = (
    "Dies ist ein Beispielabsatz für die Zerlegung mit docling. Er enthält einige Sätze und "
    "dient nur dazu, dass die Umwandlung Text, Überschriften und Tabellen erkennt."
)
TEXT_LISTE = ["Erster Punkt der Aufzählung", "Zweiter Punkt der Aufzählung"]
TABELLE = [["Messgröße", "Wert"], ["pH-Wert", "7,2"], ["Temperatur", "21 °C"]]


def make_image() -> None:
    img = PILImage.new("RGB", (240, 120), (70, 130, 180))
    img.save(BILD)


def make_docx(ziel: Path) -> None:
    doc = Document()
    doc.add_heading("Beispielmanuskript zur Prüfung", level=1)
    doc.add_paragraph(TEXT_ABSATZ)
    doc.add_heading("Aufzählung", level=2)
    for punkt in TEXT_LISTE:
        doc.add_paragraph(punkt, style="List Bullet")
    doc.add_paragraph("Tabelle eins:")
    tabelle = doc.add_table(rows=len(TABELLE), cols=2)
    for r, zeile in enumerate(TABELLE):
        for c, wert in enumerate(zeile):
            tabelle.cell(r, c).text = wert
    doc.add_picture(str(BILD), width=Inches(2))
    doc.save(ziel)


def make_pdf(ziel: Path) -> None:
    styles = getSampleStyleSheet()
    doc = SimpleDocTemplate(str(ziel), pagesize=A4)
    elemente = [
        Paragraph("Beispielmanuskript zur Prüfung", styles["Heading1"]),
        Paragraph(TEXT_ABSATZ, styles["BodyText"]),
        Paragraph("Aufzählung", styles["Heading2"]),
        *[Paragraph("• " + p, styles["BodyText"]) for p in TEXT_LISTE],
        Spacer(1, 8),
        Table(TABELLE),
        Spacer(1, 8),
        Image(str(BILD), width=160, height=80),
    ]
    doc.build(elemente)


def make_kaputt(ziel: Path) -> None:
    ziel.write_bytes(b"das ist kein gueltiges PDF\n%PDF-0.0 kaputt\n")


def main() -> None:
    make_image()
    make_docx(HERE / "beispiel.docx")
    make_pdf(HERE / "beispiel.pdf")
    make_kaputt(HERE / "kaputt.pdf")
    for name in ("beispiel.docx", "beispiel.pdf", "kaputt.pdf"):
        print(f"{name}: {(HERE / name).stat().st_size} Bytes")


if __name__ == "__main__":
    main()
