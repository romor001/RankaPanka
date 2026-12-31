import re

import pytest

from rankapanka.convert import convert_document
from rankapanka.qmd import build_qmd
from rankapanka.render import RenderError, rendern


def _qmd_aus_fixture(fixtures_dir, workdir):
    conv = convert_document(fixtures_dir / "beispiel.docx", workdir)
    (workdir / "index.qmd").write_text(
        build_qmd(conv.markdown, fallback_title="beispiel"), encoding="utf-8"
    )


def test_rendern_ergibt_html_mit_analyse(fixtures_dir, tmp_path):
    _qmd_aus_fixture(fixtures_dir, tmp_path)
    ergebnis = rendern(tmp_path)
    assert ergebnis.index.is_file()
    html = ergebnis.index.read_text(encoding="utf-8")
    assert "scientific-writing.js" in html
    assert "Beispielmanuskript zur Prüfung" in html
    assert (tmp_path / "_site").is_dir()


def test_rendern_ohne_qmd_ergibt_fehler(tmp_path):
    with pytest.raises(RenderError):
        rendern(tmp_path)


def test_codeblock_erscheint_als_text_und_wird_nicht_ausgefuehrt(tmp_path):
    markdown = (
        "Ein Absatz.\n\n"
        "```{python}\n"
        "from pathlib import Path\n"
        'Path("spur.txt").write_text("ausgefuehrt")\n'
        'print("SPUR-AUSGABE")\n'
        "```\n"
    )
    (tmp_path / "index.qmd").write_text(build_qmd(markdown, fallback_title="codeblock"),
                                        encoding="utf-8")
    ergebnis = rendern(tmp_path)
    html = ergebnis.index.read_text(encoding="utf-8")
    text = re.sub(r"<[^>]+>", "", html)
    assert "SPUR-AUSGABE" in text
    assert "write_text" in text
    assert not (tmp_path / "spur.txt").exists()


def test_kaputtes_qmd_ergibt_fehler_mit_quarto_meldung(tmp_path):
    kaputt = '---\ntitle: "kaputt"\nfilters: [gibtsnicht]\n---\n\nText\n'
    (tmp_path / "index.qmd").write_text(kaputt, encoding="utf-8")
    with pytest.raises(RenderError) as exc:
        rendern(tmp_path)
    meldung = str(exc.value)
    assert "quarto render scheiterte" in meldung
    assert "gibtsnicht" in meldung or "Error" in meldung
    assert not (tmp_path / "_site" / "index.html").exists()
