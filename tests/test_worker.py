from rankapanka.config import Settings
from rankapanka.jobs import JobStore
from rankapanka.worker import Worker, run_job


def test_kaputtes_qmd_setzt_auftrag_auf_failed_mit_quarto_meldung(monkeypatch, tmp_path,
                                                                   fixtures_dir):
    store = JobStore(tmp_path / "data")
    job = store.create("beispiel.docx", (fixtures_dir / "beispiel.docx").read_bytes(), ".docx")
    monkeypatch.setattr(
        "rankapanka.worker.build_qmd",
        lambda *args, **kwargs: '---\ntitle: "kaputt"\nfilters: [gibtsnicht]\n---\n\nText\n',
    )
    run_job(store, job.id, Settings(data_dir=tmp_path / "data"))
    geladen = store.load(job.id)
    assert geladen.state == "failed"
    assert "quarto render scheiterte" in geladen.error
    assert geladen.finished_at
    assert (store.job_dir(job.id) / "markdown.md").is_file()
    assert (store.job_dir(job.id) / "index.qmd").is_file()


def test_unlesbare_datei_setzt_auftrag_auf_failed(tmp_path, fixtures_dir):
    store = JobStore(tmp_path / "data")
    job = store.create("kaputt.pdf", (fixtures_dir / "kaputt.pdf").read_bytes(), ".pdf")
    run_job(store, job.id, Settings(data_dir=tmp_path / "data"))
    geladen = store.load(job.id)
    assert geladen.state == "failed"
    assert geladen.error


def test_worker_arbeitet_auftrag_ab(tmp_path, fixtures_dir):
    store = JobStore(tmp_path / "data")
    job = store.create("beispiel.docx", (fixtures_dir / "beispiel.docx").read_bytes(), ".docx")
    worker = Worker(store, Settings(data_dir=tmp_path / "data"))
    worker.process(job.id)
    geladen = store.load(job.id)
    assert geladen.state == "done"
    assert geladen.title == "Beispielmanuskript zur Prüfung"
    assert (store.job_dir(job.id) / "_site" / "index.html").is_file()


def test_qmd_ueberspringt_docling(monkeypatch, tmp_path):
    store = JobStore(tmp_path / "data")
    text = "---\ntitle: Direkt\n---\n\n# Überschrift\n\nEin Absatz.\n"
    job = store.create("direkt.qmd", text.encode("utf-8"), ".qmd")

    def verboten(*args, **kwargs):
        raise AssertionError("docling darf bei .qmd nicht laufen")

    monkeypatch.setattr("rankapanka.worker.convert_document", verboten)
    run_job(store, job.id, Settings(data_dir=tmp_path / "data"))
    geladen = store.load(job.id)
    assert geladen.state == "done"
    assert geladen.title == "Direkt"
    assert not (store.job_dir(job.id) / "markdown.md").exists()
    assert (store.job_dir(job.id) / "_site" / "index.html").is_file()
