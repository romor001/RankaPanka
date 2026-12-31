from rankapanka.config import Settings
from rankapanka.jobs import JobStore, cleanup_expired


def test_auftrag_anlegen_und_lesen(tmp_path):
    store = JobStore(tmp_path / "data")
    job = store.create("beispiel.docx", b"inhalt", ".docx")
    assert job.state == "queued"
    assert (store.job_dir(job.id) / "upload.docx").read_bytes() == b"inhalt"
    geladen = store.load(job.id)
    assert geladen == job
    assert store.load("../../etc") is None
    assert store.load("0123456789ab") is None


def test_update_schreibt_zustand(tmp_path):
    store = JobStore(tmp_path / "data")
    job = store.create("a.pdf", b"x", ".pdf")
    store.update(job.id, state="done", title="Titel")
    geladen = store.load(job.id)
    assert geladen.state == "done"
    assert geladen.title == "Titel"


def test_cleanup_loescht_nur_alte_auftraege(tmp_path):
    store = JobStore(tmp_path / "data")
    alt = store.create("alt.docx", b"x", ".docx")
    jung = store.create("jung.docx", b"y", ".docx")
    store.update(alt.id, created_at="2020-01-01T00:00:00+00:00")
    geloescht = cleanup_expired(store, 24)
    assert geloescht == [alt.id]
    assert store.load(alt.id) is None
    assert store.load(jung.id) is not None
    assert not store.job_dir(alt.id).exists()


def test_public_nennt_link_und_fehler(tmp_path):
    store = JobStore(tmp_path / "data")
    job = store.create("a.pdf", b"x", ".pdf")
    assert "site_url" not in job.public()
    done = store.update(job.id, state="done")
    assert done.public()["site_url"] == f"/jobs/{job.id}/"
    failed = store.update(job.id, state="failed", error="kaputt")
    assert failed.public()["error"] == "kaputt"
    assert "site_url" not in failed.public()


def test_settings_hat_datenordner_aus_umgebung(tmp_path):
    from rankapanka.config import load_settings

    s = load_settings({"RANKAPANKA_DATA_DIR": str(tmp_path / "daten")})
    assert s.data_dir == tmp_path / "daten"
    assert Settings().data_dir.as_posix() == "data"
