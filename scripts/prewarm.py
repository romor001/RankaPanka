"""Vorwärmen im Image-Bau: docling-Modelle für DOCX und PDF in den Cache laden.

Aufruf: ``/app/.venv/bin/python scripts/prewarm.py`` (im Dockerfile).
"""

from __future__ import annotations

from pathlib import Path

from rankapanka.convert import convert_document

FIXTURES = Path(__file__).resolve().parent.parent / "tests" / "fixtures"
ZIEL = Path("/tmp/rankapanka-prewarm")


def main() -> None:
    for name in ("beispiel.docx", "beispiel.pdf"):
        conversion = convert_document(FIXTURES / name, ZIEL / name)
        print(f"{name}: {len(conversion.markdown)} Zeichen")
    print("docling-Modelle liegen im Cache")


if __name__ == "__main__":
    main()
