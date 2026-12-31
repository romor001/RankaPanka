import pytest
from fastapi.testclient import TestClient

from rankapanka.app import create_app
from rankapanka.config import Settings
from rankapanka.startseite import SPRACHEN, STANDARD, TEXTE, sprache_waehlen


def _client(tmp_path) -> TestClient:
    return TestClient(create_app(settings=Settings(data_dir=tmp_path / "data")))


def test_sprache_ohne_kopf_ist_englisch():
    assert sprache_waehlen(None) == "en"
    assert sprache_waehlen("") == "en"


@pytest.mark.parametrize(
    ("kopf", "erwartet"),
    [
        ("de", "de"),
        ("de-DE,de;q=0.9,en;q=0.8", "de"),
        ("en-US,en;q=0.9,de;q=0.8", "en"),
        ("fr-CA", "fr"),
        ("fr;q=0.4,it;q=0.9", "it"),
        ("es-ES,es;q=0.8", "es"),
        ("pt-PT", "pt"),
        ("nl-BE", "nl"),
        ("sv-FI", "sv"),
        ("da-DK", "da"),
        ("no", "nb"),
        ("nn-NO", "nb"),
        ("nb", "nb"),
        ("fi", "fi"),
        ("is", "is"),
        ("ja,zh;q=0.9", "en"),
        ("*", "en"),
        ("de;q=0,fr;q=0.5", "fr"),
        ("de;q=quatsch", "en"),
    ],
)
def test_sprache_nach_accept_language(kopf, erwartet):
    assert sprache_waehlen(kopf) == erwartet


def test_angebotene_sprachen_haben_dieselben_schluessel():
    schluessel = set(TEXTE[STANDARD])
    assert set(SPRACHEN) == set(TEXTE)
    for lang in SPRACHEN:
        assert set(TEXTE[lang]) == schluessel, lang


def test_alle_sprachen_rendern_ohne_luecke(tmp_path):
    with _client(tmp_path) as client:
        for lang in SPRACHEN:
            antwort = client.get("/", headers={"Accept-Language": lang})
            assert antwort.status_code == 200, lang
            assert f'<html lang="{lang}">' in antwort.text, lang
            assert "$" not in antwort.text, lang


def test_startseite_folgt_dem_browser_auf_englisch(tmp_path):
    with _client(tmp_path) as client:
        seite = client.get("/")
        assert seite.status_code == 200
        assert '<html lang="en">' in seite.text
        assert "What the analysis shows" in seite.text
        assert "Upload" in seite.text
        assert "100 pages" in seite.text
        assert seite.headers["content-language"] == "en"
        assert "Accept-Language" in seite.headers["vary"]


def test_startseite_folgt_dem_browser_auf_franzoesisch(tmp_path):
    with _client(tmp_path) as client:
        seite = client.get("/", headers={"Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8"})
        assert '<html lang="fr">' in seite.text
        assert "Téléverser" in seite.text
        assert "Ce que montre l’analyse" in seite.text
        assert seite.headers["content-language"] == "fr"


def test_startseite_folgt_dem_browser_auf_deutsch(tmp_path):
    with _client(tmp_path) as client:
        seite = client.get("/", headers={"Accept-Language": "de-AT,de;q=0.9"})
        assert '<html lang="de">' in seite.text
        assert "Hochladen" in seite.text
        assert "Was die Analyse zeigt" in seite.text


def test_unbekannte_sprache_faellt_auf_englisch(tmp_path):
    with _client(tmp_path) as client:
        seite = client.get("/", headers={"Accept-Language": "ja-JP,ja;q=0.9"})
        assert '<html lang="en">' in seite.text
