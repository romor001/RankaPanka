import pytest

from rankapanka.convert import ConversionError, convert_document


def test_docx_ergibt_markdown_mit_ueberschrift_und_tabelle(fixtures_dir, tmp_path):
    conv = convert_document(fixtures_dir / "beispiel.docx", tmp_path)
    md = conv.markdown
    assert "Beispielmanuskript zur Prüfung" in md
    assert any(line.startswith("#") for line in md.splitlines())
    assert "| pH-Wert" in md and "| 7,2" in md
    assert conv.title == "Beispielmanuskript zur Prüfung"


def test_docx_bilder_als_dateien(fixtures_dir, tmp_path):
    conv = convert_document(fixtures_dir / "beispiel.docx", tmp_path)
    assert conv.pictures, "Bilddatei erwartet"
    assert all(p.is_file() and p.stat().st_size > 0 for p in conv.pictures)
    assert "base64" not in conv.markdown
    assert "pictures/" in conv.markdown


def test_pdf_wird_zerlegt(fixtures_dir, tmp_path):
    conv = convert_document(fixtures_dir / "beispiel.pdf", tmp_path)
    assert "Beispielmanuskript zur Prüfung" in conv.markdown


def test_kaputtes_pdf_ergibt_fehler(fixtures_dir, tmp_path):
    with pytest.raises(ConversionError) as exc:
        convert_document(fixtures_dir / "kaputt.pdf", tmp_path)
    assert "kaputt.pdf" in str(exc.value)


def test_fehlende_datei_ergibt_fehler(tmp_path):
    with pytest.raises(ConversionError):
        convert_document(tmp_path / "gibtsnicht.docx", tmp_path)
