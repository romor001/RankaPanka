import time

from fastapi.testclient import TestClient

from rankapanka.app import create_app
from rankapanka.config import Settings
from rankapanka.jobs import JobStore

DOCX_MIME = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"


def _client(tmp_path, **einstellungen) -> TestClient:
    return TestClient(create_app(settings=Settings(data_dir=tmp_path / "data", **einstellungen)))


def _warten(client: TestClient, job_id: str, timeout_s: float = 180.0) -> dict:
    ende = time.time() + timeout_s
    while time.time() < ende:
        antwort = client.get(f"/api/jobs/{job_id}")
        assert antwort.status_code == 200
        daten = antwort.json()
        if daten["state"] in ("done", "failed"):
            return daten
        time.sleep(0.25)
    raise AssertionError(f"Auftrag {job_id} wurde nicht fertig")


def _docx(fixtures_dir):
    return ("beispiel.docx", (fixtures_dir / "beispiel.docx").read_bytes(), DOCX_MIME)


def test_upload_docx_ergibt_website_mit_analyse(tmp_path, fixtures_dir):
    with _client(tmp_path) as client:
        antwort = client.post("/api/jobs", files={"file": _docx(fixtures_dir)})
        assert antwort.status_code == 201
        daten = antwort.json()
        assert daten["id"]
        assert daten["state"] in ("queued", "running")
        assert daten["status_url"] == f"/api/jobs/{daten['id']}"

        fertig = _warten(client, daten["id"])
        assert fertig["state"] == "done"
        assert fertig["site_url"] == f"/jobs/{daten['id']}/"

        seite = client.get(fertig["site_url"])
        assert seite.status_code == 200
        assert seite.headers["content-type"].startswith("text/html")
        assert "scientific-writing.js" in seite.text
        assert "Beispielmanuskript zur Prüfung" in seite.text

        # Bilder und Skripte der Seite sind abrufbar
        bilder = list((tmp_path / "data" / "jobs" / daten["id"] / "pictures").glob("*.png"))
        assert bilder
        bild = client.get(f"/jobs/{daten['id']}/pictures/{bilder[0].name}")
        assert bild.status_code == 200


def test_upload_pdf_wird_angenommen(tmp_path, fixtures_dir):
    with _client(tmp_path) as client:
        antwort = client.post(
            "/api/jobs",
            files={"file": ("beispiel.pdf", (fixtures_dir / "beispiel.pdf").read_bytes(),
                            "application/pdf")},
        )
        assert antwort.status_code == 201
        assert antwort.json()["state"] in ("queued", "running")


QMD_TEXT = """---
title: Quarto-Eingabe
lang: de-DE
author: Rolf
---

## Einleitung

Ein Absatz Text.

```{python}
print("wird nicht ausgefuehrt")
```
"""


def test_upload_qmd_wird_ohne_docling_gerendert(tmp_path):
    with _client(tmp_path) as client:
        antwort = client.post(
            "/api/jobs",
            files={"file": ("notiz.qmd", QMD_TEXT.encode(), "text/markdown")},
        )
        assert antwort.status_code == 201
        daten = _warten(client, antwort.json()["id"])
        assert daten["state"] == "done"
        assert daten["title"] == "Quarto-Eingabe"
        seite = client.get(daten["site_url"])
        assert seite.status_code == 200
        assert "scientific-writing.js" in seite.text
        assert "Einleitung" in seite.text

        ordner = client.app.state.store.job_dir(daten["id"])
        assert not (ordner / "markdown.md").exists()
        qmd = (ordner / "index.qmd").read_text(encoding="utf-8")
        assert "author: Rolf" in qmd
        assert "scientific-writing" in qmd


def test_upload_markdown_bekommt_quarto_kopf(tmp_path):
    text = "# Mein Bericht\n\nEin Absatz aus Markdown.\n"
    with _client(tmp_path) as client:
        antwort = client.post(
            "/api/jobs",
            files={"file": ("bericht.md", text.encode(), "text/markdown")},
        )
        assert antwort.status_code == 201
        daten = _warten(client, antwort.json()["id"])
        assert daten["state"] == "done", daten.get("error")
        assert daten["title"] == "Mein Bericht"
        seite = client.get(daten["site_url"])
        assert seite.status_code == 200
        assert "scientific-writing.js" in seite.text
        assert "Ein Absatz aus Markdown." in seite.text

        ordner = client.app.state.store.job_dir(daten["id"])
        assert not (ordner / "markdown.md").exists()
        qmd = (ordner / "index.qmd").read_text(encoding="utf-8")
        assert "scientific-writing" in qmd
        assert "title: Mein Bericht" in qmd
        assert "format: html" in qmd


def test_upload_markdown_mit_kaputtem_kopf_rendert_trotzdem(tmp_path):
    text = "---\n\n# Bericht\n\nAbsatz.\n\n---\n\nMehr Text.\n"
    with _client(tmp_path) as client:
        antwort = client.post(
            "/api/jobs",
            files={"file": ("bericht.markdown", text.encode(), "text/markdown")},
        )
        assert antwort.status_code == 201
        daten = _warten(client, antwort.json()["id"])
        assert daten["state"] == "done", daten.get("error")
        assert daten["title"] == "Bericht"


def test_qmd_mit_brand_datei_und_typst_wird_trotzdem_website(tmp_path):
    text = (
        "---\n"
        'title: "Collaboration Plan"\n'
        "brand: _brand.yml\n"
        "format:\n"
        "  typst:\n"
        "    papersize: a4\n"
        "---\n\n# Executive Summary\n\nEin Absatz.\n"
    )
    with _client(tmp_path) as client:
        antwort = client.post(
            "/api/jobs",
            files={"file": ("plan.qmd", text.encode(), "text/markdown")},
        )
        assert antwort.status_code == 201
        daten = _warten(client, antwort.json()["id"])
        assert daten["state"] == "done", daten.get("error")
        assert daten["title"] == "Collaboration Plan"
        seite = client.get(daten["site_url"])
        assert seite.status_code == 200
        assert "scientific-writing.js" in seite.text


def test_qmd_mit_kaputtem_kopf_ergibt_failed(tmp_path):
    with _client(tmp_path) as client:
        antwort = client.post(
            "/api/jobs",
            files={"file": ("kaputt.qmd", b"---\ntitle: [kaputt\n---\n\nText.\n", "text/markdown")},
        )
        assert antwort.status_code == 201
        daten = _warten(client, antwort.json()["id"])
        assert daten["state"] == "failed"
        assert "gültiges YAML" in daten["error"]


def test_qmd_nicht_utf8_gibt_400(tmp_path):
    with _client(tmp_path) as client:
        antwort = client.post(
            "/api/jobs",
            files={"file": ("notiz.qmd", b"\xff\xfe\x00kaputt", "text/markdown")},
        )
        assert antwort.status_code == 400
        assert client.app.state.store.list() == []


def test_falscher_dateityp_gibt_415(tmp_path):
    with _client(tmp_path) as client:
        antwort = client.post("/api/jobs", files={"file": ("notiz.txt", b"hallo", "text/plain")})
        assert antwort.status_code == 415
        assert ".docx" in antwort.json()["detail"]
        assert ".pdf" in antwort.json()["detail"]
        assert ".qmd" in antwort.json()["detail"]
        assert ".md" in antwort.json()["detail"]
        assert client.app.state.store.list() == []


def test_leere_datei_gibt_400(tmp_path):
    with _client(tmp_path) as client:
        antwort = client.post("/api/jobs", files={"file": ("leer.docx", b"", DOCX_MIME)})
        assert antwort.status_code == 400
        assert client.app.state.store.list() == []


def test_zu_grosse_datei_gibt_413(tmp_path, fixtures_dir):
    with _client(tmp_path, max_upload_mb=1) as client:
        gross = (fixtures_dir / "beispiel.docx").read_bytes() + b"\0" * (1024 * 1024)
        antwort = client.post("/api/jobs", files={"file": ("gross.docx", gross, DOCX_MIME)})
        assert antwort.status_code == 413
        assert "1 MB" in antwort.json()["detail"]
        assert client.app.state.store.list() == []


def test_pdf_mit_zu_vielen_seiten_gibt_400(tmp_path, fixtures_dir):
    with _client(tmp_path, max_pages=0) as client:
        antwort = client.post(
            "/api/jobs",
            files={"file": ("beispiel.pdf", (fixtures_dir / "beispiel.pdf").read_bytes(),
                            "application/pdf")},
        )
        assert antwort.status_code == 400
        assert "1 Seiten" in antwort.json()["detail"]
        assert client.app.state.store.list() == []


def test_unbekannter_auftrag_gibt_404(tmp_path):
    with _client(tmp_path) as client:
        assert client.get("/api/jobs/gibtsnicht").status_code == 404
        assert client.get("/jobs/0123456789ab/").status_code == 404


def test_kaputtes_dokument_ergibt_failed_mit_fehler(tmp_path, fixtures_dir):
    with _client(tmp_path) as client:
        antwort = client.post(
            "/api/jobs",
            files={"file": ("kaputt.docx", b"das ist kein Word-Dokument", DOCX_MIME)},
        )
        assert antwort.status_code == 201
        daten = _warten(client, antwort.json()["id"])
        assert daten["state"] == "failed"
        assert daten["error"]
        assert client.get(f"/jobs/{daten['id']}/").status_code == 404


def test_startseite_zeigt_grenzen(tmp_path):
    with _client(tmp_path) as client:
        seite = client.get("/", headers={"Accept-Language": "de-DE"})
        assert seite.status_code == 200
        assert "20 MB" in seite.text
        assert "100 Seiten" in seite.text
        assert "24 Stunden" in seite.text
        assert 'type="file"' in seite.text


def test_startseite_erklaert_und_verweist_auf_die_erweiterung(tmp_path):
    with _client(tmp_path) as client:
        seite = client.get("/", headers={"Accept-Language": "de-DE"})
        assert "https://github.com/lsbjordao/quarto-scientific-writing" in seite.text
        assert "https://lsbjordao.github.io/quarto-scientific-writing/" in seite.text
        assert "Was die Analyse zeigt" in seite.text
        assert "grid-template-columns" in seite.text


def test_fuss_nennt_den_datenschutz_hinweis(tmp_path):
    with _client(tmp_path) as client:
        seite = client.get("/")
        assert "compromise.js" in seite.text
        assert "cdn.jsdelivr.net" in seite.text
        assert "nlp-cdn" not in seite.text
        assert (
            "https://github.com/lsbjordao/quarto-scientific-writing#privacy--network"
            in seite.text
        )


def test_health(tmp_path):
    with _client(tmp_path) as client:
        antwort = client.get("/health")
        assert antwort.status_code == 200
        assert antwort.json() == {"status": "ok"}


def test_cleanup_entfernt_abgelaufenen_auftrag(tmp_path, fixtures_dir):
    with _client(tmp_path) as client:
        antwort = client.post("/api/jobs", files={"file": _docx(fixtures_dir)})
        job_id = antwort.json()["id"]
        assert _warten(client, job_id)["state"] == "done"
        assert client.get(f"/jobs/{job_id}/").status_code == 200

        store: JobStore = client.app.state.store
        store.update(job_id, created_at="2020-01-01T00:00:00+00:00")
        client.app.state.worker.cleanup()

        assert client.get(f"/jobs/{job_id}/").status_code == 404
        assert client.get(f"/api/jobs/{job_id}").status_code == 404
        assert not (store.jobs_dir / job_id).exists()


def test_ohne_zugangsdaten_ist_alles_offen(tmp_path):
    with _client(tmp_path) as client:
        assert client.get("/").status_code == 200


def test_basic_auth_schuetzt_alle_seiten(tmp_path):
    with _client(tmp_path, basic_auth_user="rankapanka", basic_auth_password="geheim") as client:
        antwort = client.get("/")
        assert antwort.status_code == 401
        assert antwort.headers["www-authenticate"].startswith("Basic ")
        assert client.get("/api/jobs/abcdefabcdef").status_code == 401
        antwort = client.post(
            "/api/jobs", files={"file": ("x.docx", b"x", DOCX_MIME)}
        )
        assert antwort.status_code == 401
        assert client.get("/", auth=("rankapanka", "falsch")).status_code == 401
        assert client.get("/", auth=("falsch", "geheim")).status_code == 401
        assert client.get("/", auth=("rankapanka", "geheim")).status_code == 200
        assert client.get("/health").status_code == 200
