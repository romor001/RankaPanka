from rankapanka.config import load_settings

KEYS = (
    "RANKAPANKA_MAX_UPLOAD_MB",
    "RANKAPANKA_MAX_PAGES",
    "RANKAPANKA_RETENTION_HOURS",
    "RANKAPANKA_LANG",
)


def _clear(monkeypatch):
    for key in KEYS:
        monkeypatch.delenv(key, raising=False)


def test_defaults(monkeypatch):
    _clear(monkeypatch)
    s = load_settings()
    assert s.max_upload_mb == 20
    assert s.max_upload_bytes == 20 * 1024 * 1024
    assert s.max_pages == 100
    assert s.retention_hours == 24
    assert s.lang == "en-US"


def test_override(monkeypatch):
    _clear(monkeypatch)
    monkeypatch.setenv("RANKAPANKA_MAX_UPLOAD_MB", "7")
    monkeypatch.setenv("RANKAPANKA_MAX_PAGES", "5")
    monkeypatch.setenv("RANKAPANKA_RETENTION_HOURS", "2")
    monkeypatch.setenv("RANKAPANKA_LANG", "de-DE")
    s = load_settings()
    assert s.max_upload_mb == 7
    assert s.max_upload_bytes == 7 * 1024 * 1024
    assert s.max_pages == 5
    assert s.retention_hours == 2
    assert s.lang == "de-DE"
