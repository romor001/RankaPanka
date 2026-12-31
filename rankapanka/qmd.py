"""Quarto-Dokument (``.qmd``) aus Markdown bauen und hochgeladene ``.qmd`` vorbereiten."""

from __future__ import annotations

import re
from collections.abc import Collection
from dataclasses import dataclass

import yaml

from rankapanka.convert import first_heading

FILTER_NAME = "scientific-writing"
_FRONT_MATTER = re.compile(r"\A---[ \t]*\r?\n(.*?)\r?\n---[ \t]*(?:\r?\n|\Z)", re.DOTALL)


class QmdError(Exception):
    """Die hochgeladene Quarto-Datei ist nicht brauchbar."""


_DATEI_SCHLUESSEL = ("brand", "bibliography", "csl")


def _datei_fehlt(wert: str, vorhanden: Collection[str]) -> bool:
    return "://" not in wert and wert not in vorhanden


def _fehlende_dateien_entfernen(kopf: dict, vorhanden: Collection[str]) -> None:
    """Schlüssel, die auf eine nicht mitgelieferte Datei zeigen (z. B. ``brand``), streichen."""
    for schluessel in _DATEI_SCHLUESSEL:
        wert = kopf.get(schluessel)
        if isinstance(wert, str):
            if _datei_fehlt(wert, vorhanden):
                del kopf[schluessel]
        elif isinstance(wert, list) and wert:
            if all(isinstance(w, str) and _datei_fehlt(w, vorhanden) for w in wert):
                del kopf[schluessel]


def _nur_html(kopf: dict) -> None:
    """Der Dienst liefert eine Website: alle anderen Ausgabeformate fallen weg."""
    wert = kopf.get("format")
    if isinstance(wert, dict):
        kopf["format"] = {"html": wert["html"]} if "html" in wert else "html"
    elif wert != "html":
        kopf["format"] = "html"


@dataclass(frozen=True)
class PreparedQmd:
    """Fertiges ``.qmd`` für den Renderlauf und sein Titel."""

    qmd: str
    title: str


def build_qmd(markdown: str, *, fallback_title: str, lang: str = "en-US") -> str:
    """Liefert ein ``.qmd``: YAML-Kopf (title, lang, filters) und darunter das Markdown.

    Der Titel ist die erste Überschrift des Markdowns; gibt es keine, gilt ``fallback_title``
    (in der Regel der Dateiname ohne Endung).
    """
    titel = first_heading(markdown) or fallback_title
    kopf = {
        "title": titel,
        "lang": lang,
        "filters": [FILTER_NAME],
    }
    yaml_text = yaml.safe_dump(kopf, sort_keys=False, allow_unicode=True).strip()
    return f"---\n{yaml_text}\n---\n\n{markdown.rstrip()}\n"


def build_qmd_from_document(
    text: str,
    *,
    fallback_title: str,
    lang: str = "en-US",
    vorhanden: Collection[str] = (),
    tolerant: bool = False,
) -> PreparedQmd:
    """Bereitet ein hochgeladenes ``.qmd`` oder ``.md`` auf — ohne docling.

    Der Kopf bleibt erhalten (Titel, Autor, Format-Optionen …); ergänzt werden ``filters`` um
    ``scientific-writing``, ``title`` (erste Überschrift oder Dateiname) und ``lang``. Gerendert
    wird immer HTML; Schlüssel, die auf nicht mitgelieferte Dateien zeigen (``brand``,
    ``bibliography``, ``csl``), fallen weg — ``vorhanden`` nennt die Dateien im Auftragsordner.

    ``tolerant`` gilt für Markdown: Ein Block zwischen ``---``-Zeilen ist dort oft nur eine
    Trennlinie; passt er nicht als YAML-Kopf, bleibt der ganze Text Rumpf.
    """
    treffer = _FRONT_MATTER.match(text)
    if treffer:
        rumpf = text[treffer.end() :]
        try:
            kopf = yaml.safe_load(treffer.group(1)) or {}
        except yaml.YAMLError as exc:
            if not tolerant:
                raise QmdError(f"Kopf der Quarto-Datei ist kein gültiges YAML: {exc}") from exc
            kopf, rumpf = {}, text
        if not isinstance(kopf, dict):
            if not tolerant:
                raise QmdError("Kopf der Quarto-Datei ist keine Zuordnung (Schlüssel: Wert).")
            kopf, rumpf = {}, text
    else:
        kopf = {}
        rumpf = text

    filter_wert = kopf.get("filters")
    if filter_wert is None:
        kopf["filters"] = [FILTER_NAME]
    elif isinstance(filter_wert, str):
        kopf["filters"] = (
            [FILTER_NAME] if filter_wert == FILTER_NAME else [filter_wert, FILTER_NAME]
        )
    elif isinstance(filter_wert, list):
        if FILTER_NAME not in filter_wert:
            kopf["filters"] = [*filter_wert, FILTER_NAME]
    else:
        raise QmdError("filters im Kopf der Quarto-Datei muss eine Liste sein.")

    titel = kopf.get("title")
    if not titel:
        titel = first_heading(rumpf) or fallback_title
        kopf["title"] = titel
    kopf.setdefault("lang", lang)
    _nur_html(kopf)
    _fehlende_dateien_entfernen(kopf, vorhanden)

    yaml_text = yaml.safe_dump(kopf, sort_keys=False, allow_unicode=True).strip()
    qmd = f"---\n{yaml_text}\n---\n\n{rumpf.lstrip()}"
    if not qmd.endswith("\n"):
        qmd += "\n"
    return PreparedQmd(qmd=qmd, title=str(titel))
