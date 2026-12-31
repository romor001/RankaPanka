import zipfile

from rankapanka.convert import convert_document
from rankapanka.docx_repair import docx_bereitstellen, repariere_docx


def _crc_nullen(pfad, name: str) -> None:
    """Setzt die Prüfsumme eines Eintrags auf 0 (wie manche Schreibprogramme)."""
    daten = bytearray(pfad.read_bytes())
    with zipfile.ZipFile(pfad) as zf:
        info = zf.getinfo(name)
    assert daten[info.header_offset : info.header_offset + 4] == b"PK\x03\x04"
    daten[info.header_offset + 14 : info.header_offset + 18] = b"\0\0\0\0"
    pos = 0
    while True:
        pos = daten.find(b"PK\x01\x02", pos)
        if pos < 0:
            break
        nlen = int.from_bytes(daten[pos + 28 : pos + 30], "little")
        if bytes(daten[pos + 46 : pos + 46 + nlen]) == name.encode():
            daten[pos + 16 : pos + 20] = b"\0\0\0\0"
        pos += 4
    pfad.write_bytes(bytes(daten))


def _kaputter_docx(fixtures_dir, tmp_path):
    ziel = tmp_path / "kaputt_im_zip.docx"
    ziel.write_bytes((fixtures_dir / "beispiel.docx").read_bytes())
    _crc_nullen(ziel, "word/document.xml")
    return ziel


def test_gueltiges_docx_bleibt_unverändert(fixtures_dir, tmp_path):
    quelle = fixtures_dir / "beispiel.docx"
    assert docx_bereitstellen(quelle, tmp_path / "repariert.docx") == quelle
    assert not (tmp_path / "repariert.docx").exists()


def test_docx_mit_falscher_pruefsumme_wird_repariert(fixtures_dir, tmp_path):
    kaputt = _kaputter_docx(fixtures_dir, tmp_path)
    with zipfile.ZipFile(kaputt) as zf:
        assert zf.testzip() is not None

    repariert = docx_bereitstellen(kaputt, tmp_path / "repariert.docx")
    assert repariert == tmp_path / "repariert.docx"
    with zipfile.ZipFile(repariert) as zf:
        assert zf.testzip() is None
        assert zf.read("word/document.xml") == zipfile.ZipFile(
            fixtures_dir / "beispiel.docx"
        ).read("word/document.xml")


def test_repariere_docx_bei_nicht_archiv_ergibt_fehler(tmp_path):
    datei = tmp_path / "kein.zip"
    datei.write_bytes(b"das ist kein ZIP")
    assert docx_bereitstellen(datei, tmp_path / "repariert.docx") == datei


def test_convert_document_repariert_falsche_pruefsumme(fixtures_dir, tmp_path):
    kaputt = _kaputter_docx(fixtures_dir, tmp_path)
    conv = convert_document(kaputt, tmp_path / "out")
    assert conv.title == "Beispielmanuskript zur Prüfung"
    assert conv.pictures
    assert not (tmp_path / "out" / "_repariert.docx").exists()


def test_repariere_docx_direkt(fixtures_dir, tmp_path):
    kaputt = _kaputter_docx(fixtures_dir, tmp_path)
    ziel = repariere_docx(kaputt, tmp_path / "neu.docx")
    assert ziel.is_file()
    assert zipfile.ZipFile(ziel).testzip() is None
