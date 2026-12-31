import pytest
import yaml

from rankapanka.qmd import QmdError, build_qmd, build_qmd_from_document


def _kopf(qmd: str) -> dict:
    teile = qmd.split("---")
    return yaml.safe_load(teile[1])


def test_kopf_mit_titel_aus_erster_ueberschrift():
    qmd = build_qmd("# Mein Titel\n\nEin Absatz.\n", fallback_title="datei", lang="de-DE")
    kopf = _kopf(qmd)
    assert kopf["title"] == "Mein Titel"
    assert kopf["lang"] == "de-DE"
    assert kopf["filters"] == ["scientific-writing"]
    assert "Ein Absatz." in qmd


def test_fallback_titel_ohne_ueberschrift():
    qmd = build_qmd("nur Text, keine Überschrift", fallback_title="dateiname", lang="en-US")
    kopf = _kopf(qmd)
    assert kopf["title"] == "dateiname"
    assert kopf["lang"] == "en-US"


def test_voreinstellung_lang():
    qmd = build_qmd("text", fallback_title="x")
    assert _kopf(qmd)["lang"] == "en-US"


def test_hochgeladenes_qmd_ohne_kopf_bekommt_filter_und_titel():
    vorbereitet = build_qmd_from_document(
        "# Abschnitt\n\nText.\n", fallback_title="notiz", lang="de-DE"
    )
    kopf = _kopf(vorbereitet.qmd)
    assert kopf["filters"] == ["scientific-writing"]
    assert kopf["title"] == "Abschnitt"
    assert kopf["lang"] == "de-DE"
    assert vorbereitet.title == "Abschnitt"
    assert "Text." in vorbereitet.qmd


def test_hochgeladenes_qmd_behaelt_kopf_und_ergaenzt_filter():
    text = "---\ntitle: Meine Arbeit\nauthor: Rolf\nlang: de-DE\n---\n\nHallo.\n"
    vorbereitet = build_qmd_from_document(text, fallback_title="datei", lang="en-US")
    kopf = _kopf(vorbereitet.qmd)
    assert kopf["title"] == "Meine Arbeit"
    assert kopf["author"] == "Rolf"
    assert kopf["lang"] == "de-DE"
    assert kopf["filters"] == ["scientific-writing"]
    assert vorbereitet.title == "Meine Arbeit"


def test_vorhandene_filter_bleiben_stehen():
    text = "---\ntitle: T\nfilters: [scientific-writing, andere]\n---\n\nText.\n"
    vorbereitet = build_qmd_from_document(text, fallback_title="x")
    assert _kopf(vorbereitet.qmd)["filters"] == ["scientific-writing", "andere"]

    text = "---\ntitle: T\nfilters: scientific-writing\n---\n\nText.\n"
    assert _kopf(build_qmd_from_document(text, fallback_title="x").qmd)["filters"] == [
        "scientific-writing"
    ]

    text = "---\ntitle: T\nfilters: [andere]\n---\n\nText.\n"
    assert _kopf(build_qmd_from_document(text, fallback_title="x").qmd)["filters"] == [
        "andere",
        "scientific-writing",
    ]


def test_qmd_titel_faellt_auf_dateinamen_zurueck():
    vorbereitet = build_qmd_from_document("nur Text, keine Überschrift\n", fallback_title="notiz")
    assert vorbereitet.title == "notiz"
    assert _kopf(vorbereitet.qmd)["title"] == "notiz"


def test_qmd_mit_kaputtem_kopf_ergibt_fehler():
    with pytest.raises(QmdError):
        build_qmd_from_document("---\ntitle: [kaputt\n---\n\nText.\n", fallback_title="x")

    with pytest.raises(QmdError):
        build_qmd_from_document("---\n- nur eine Liste\n---\n\nText.\n", fallback_title="x")


def test_format_wird_html_und_fehlende_dateien_fallen_weg():
    text = (
        "---\n"
        'title: "Plan"\n'
        "brand: _brand.yml\n"
        "format:\n"
        "  typst:\n"
        "    papersize: a4\n"
        "---\n\nText.\n"
    )
    kopf = _kopf(build_qmd_from_document(text, fallback_title="x").qmd)
    assert kopf["format"] == "html"
    assert "brand" not in kopf


def test_html_optionen_bleiben_stehen():
    text = "---\ntitle: T\nformat:\n  html:\n    toc: true\n  typst: default\n---\n\nText.\n"
    kopf = _kopf(build_qmd_from_document(text, fallback_title="x").qmd)
    assert kopf["format"] == {"html": {"toc": True}}


def test_vorhandene_datei_bleibt():
    text = "---\ntitle: T\nbrand: _brand.yml\nbibliography: refs.bib\n---\n\nText.\n"
    kopf = _kopf(build_qmd_from_document(text, fallback_title="x", vorhanden={"_brand.yml"}).qmd)
    assert kopf["brand"] == "_brand.yml"
    assert "bibliography" not in kopf


def test_markdown_ohne_kopf_bekommt_generischen_kopf():
    text = "# Bericht\n\nEin Absatz.\n"
    vorbereitet = build_qmd_from_document(text, fallback_title="notiz", lang="de-DE", tolerant=True)
    kopf = _kopf(vorbereitet.qmd)
    assert kopf["title"] == "Bericht"
    assert kopf["lang"] == "de-DE"
    assert kopf["filters"] == ["scientific-writing"]
    assert kopf["format"] == "html"
    assert vorbereitet.title == "Bericht"


def test_markdown_mit_trennlinie_statt_kopf_bleibt_ganz_rumpf():
    text = "---\n\n# Bericht\n\nAbsatz.\n\n---\n\nNoch mehr.\n"
    vorbereitet = build_qmd_from_document(text, fallback_title="notiz", tolerant=True)
    assert vorbereitet.title == "Bericht"
    assert "Noch mehr." in vorbereitet.qmd
    assert vorbereitet.qmd.count("---") >= 2


def test_markdown_mit_front_matter_behaelt_autor():
    text = "---\ntitle: Notiz\nauthor: Rolf\n---\n\nText.\n"
    kopf = _kopf(build_qmd_from_document(text, fallback_title="x", tolerant=True).qmd)
    assert kopf["title"] == "Notiz"
    assert kopf["author"] == "Rolf"
