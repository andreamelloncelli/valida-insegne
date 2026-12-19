"""Catalogo dei voli reali di `data/VoliTest` e caricamento con cache.

Le aspettative vengono da tre fonti, dichiarate in `FlightCase.source`:

- `perizia`: analisi scritte dall'esaminatore (i .txt e .docx nelle cartelle);
- `cartella`: la prova tentata secondo il nome della cartella. E' l'obiettivo,
  non l'esito omologato: dove il validatore oggi da' altro il caso e' un
  `xfail` da verificare, non un'aspettativa invertita;
- `cartella fallita`: la cartella dichiara il volo fallito.

La cartella non e' versionata (contiene i nomi dei piloti): se manca, i test
che la usano vengono saltati. I voli si indicano con identificativi neutri
(`volo-001`, ...) risolti da `data/VoliTest/indice.json`, anch'esso non
versionato: associa ogni identificativo al percorso reale del file. Nel
repository non devono comparire nomi di persone.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

from silverc.analysis import FlightAnalysis, analyse
from silverc.igc import Flight, parse_igc
from silverc.rules import BADGES
from silverc.validator import Requirement, ValidationReport, Verdict, validate_badge

DATA_DIR = Path(__file__).resolve().parent.parent / "data" / "VoliTest"
_INDEX_FILE = DATA_DIR / "indice.json"
INDEX: dict[str, str] = (
    json.loads(_INDEX_FILE.read_text(encoding="utf-8")) if _INDEX_FILE.is_file() else {}
)
_REVERSE = {path: flight_id for flight_id, path in INDEX.items()}


def _flight_ids() -> list[str]:
    """Identificativi neutri di tutti i file IGC presenti nella cartella."""
    if not DATA_DIR.is_dir():
        return []
    ids, unlisted = [], 0
    for path in sorted(str(p.relative_to(DATA_DIR)) for p in DATA_DIR.glob("*/*.[iI][gG][cC]")):
        if path in _REVERSE:
            ids.append(_REVERSE[path])
        else:
            unlisted += 1
            ids.append(f"non-indicizzato-{unlisted:03d}")
            INDEX[ids[-1]] = path
    return ids


ALL_IGC: list[str] = _flight_ids()

# Voli con perizia scritta.
PERIZIA_50_A = "volo-001"
PERIZIA_50_B = "volo-002"
PERIZIA_50_C = "volo-003"
PERIZIA_300_A = "volo-004"
PERIZIA_500_A = "volo-005"

# Stesso volo in piu' file.
COPIE_QUOTA_A = ("volo-006",
             "volo-007")
COPIE_DURATA_A = ("volo-008",
           "volo-009")
COPIE_500_A = ("volo-010",
                    "volo-011")
COPIE_50_A = ("volo-012", "volo-013")
COPIE_750_A = ("volo-014", "volo-015")
COPIE_50_B = ("volo-016",
          "volo-017")

FRAMMENTO_300_A = "volo-018"
VOLO_300_A = "volo-019"
FALLITO_5H_A = "volo-020"
FALLITO_50_A = "volo-021"
ZERO_DECLARATIONS = (FALLITO_5H_A, FALLITO_50_A, COPIE_750_A[0])

SILVER_COMPLETE = (
    "volo-022",
    "volo-023",
    COPIE_50_B[1],
    PERIZIA_50_B,
)
SILVER_INCOMPLETE = (FALLITO_50_A, "volo-024")


def igc_path(flight_id: str) -> Path:
    """Percorso reale del file IGC di un volo indicato con l'identificativo neutro."""
    return DATA_DIR / INDEX.get(flight_id, flight_id)


@lru_cache(maxsize=None)
def load(rel_path: str) -> tuple[Flight, FlightAnalysis]:
    """Parse e analisi di un volo, una sola volta per sessione."""
    flight = parse_igc(igc_path(rel_path))
    return flight, analyse(flight)


@lru_cache(maxsize=None)
def report(rel_path: str, badge: str) -> ValidationReport:
    flight, analysis = load(rel_path)
    return validate_badge(flight, analysis, BADGES[badge])


def requirement(rep: ValidationReport, code: str) -> Requirement:
    return next(r for r in rep.requirements if r.code == code)


def km(measured: str) -> float:
    """'51.99 km' -> 51.99"""
    return float(measured.split()[0])


@dataclass(frozen=True)
class FlightCase:
    path: str
    badge: str
    code: str
    expected: Verdict
    source: str
    xfail: str | None = None

    @property
    def id(self) -> str:
        return f"{self.path.split('/')[0]}|{Path(self.path).name}|{self.badge}-{self.code}"


def _claim(path: str, badge: str, code: str, xfail: str | None = None) -> FlightCase:
    return FlightCase(path, badge, code, Verdict.PASS, "cartella", xfail)


_SILVER_ALL = [
    _claim(path, "argento", code)
    for path in SILVER_COMPLETE[:3]
    for code in ("durata", "distanza", "quota")
]

CLAIMS: list[FlightCase] = _SILVER_ALL + [
    # Argento, una prova per cartella.
    _claim("volo-025", "argento", "distanza"),
    _claim("volo-026", "argento", "distanza"),
    _claim("volo-027",
           "argento", "durata"),
    _claim("volo-028",
           "argento", "quota"),
    _claim("volo-029", "argento", "quota"),
    _claim("volo-024", "argento", "quota"),
    _claim(COPIE_QUOTA_A[1], "argento", "quota"),
    _claim("volo-030", "argento", "distanza"),
    _claim("volo-031", "argento", "durata"),
    _claim("volo-032", "argento", "distanza"),
    _claim("volo-033", "argento", "distanza"),
    _claim("volo-034",
           "argento", "distanza"),
    _claim(FALLITO_5H_A, "argento", "durata"),
    FlightCase(FALLITO_50_A, "argento", "distanza", Verdict.FAIL, "cartella fallita"),
    # Argento, discordanze da verificare.
    _claim(COPIE_DURATA_A[1], "argento", "durata",
           "da verificare: 4h32m dopo lo sgancio, i B-record coprono solo 4h42m"),
    _claim("volo-035",
           "argento", "quota", "da verificare: 984 m GNSS contro 1100 m (971 m barometrici)"),
    _claim(COPIE_50_A[0], "argento", "distanza", "da verificare: 45.2 km dallo sgancio"),
    _claim(COPIE_50_A[1], "argento", "distanza", "da verificare: 45.2 km dallo sgancio"),
    _claim("volo-036", "argento", "distanza",
           "da verificare: 45.1 km dallo sgancio"),
    _claim("volo-037", "argento", "distanza",
           "da verificare: 48.6 km dallo sgancio"),
    # Oro, guadagno di 3000 m.
    _claim("volo-038", "oro", "quota"),
    _claim("volo-039", "oro", "quota"),
    _claim("volo-040", "oro", "quota"),
    _claim("volo-041", "oro", "quota"),
    _claim(COPIE_750_A[0], "oro", "quota"),
    _claim(COPIE_750_A[1], "oro", "quota"),
    _claim("volo-042", "oro", "quota",
           "da verificare: 3088 m GNSS contro 3100 m, AL LIMITE"),
    _claim("volo-043", "oro", "quota",
           "da verificare: 2890 m GNSS contro 3100 m"),
    # Oro, distanza di 300 km e oltre.
    _claim("volo-044", "oro", "distanza"),
    _claim("volo-045", "oro", "distanza"),
    _claim("volo-046", "oro", "distanza"),
    _claim("volo-047", "oro", "distanza"),
    _claim("volo-048", "oro", "distanza"),
    _claim("volo-049", "oro", "distanza"),
    _claim("volo-050", "oro", "distanza"),
    _claim("volo-051", "oro", "distanza"),
    _claim("volo-052", "oro", "distanza"),
    _claim("volo-053", "oro", "distanza"),
    _claim(COPIE_500_A[0], "oro", "distanza"),
    _claim(COPIE_500_A[1], "oro", "distanza"),
    _claim("volo-054", "oro", "distanza"),
    _claim("volo-055", "oro", "distanza"),
    _claim(COPIE_750_A[1], "oro", "distanza"),
    _claim("volo-056", "oro", "distanza",
           "da verificare: virate dichiarate non raggiunte (percorso non completato)"),
    _claim("volo-057", "oro", "distanza",
           "da verificare: dichiarazione del 30/11/2016, percorso valutato 88 km"),
    _claim("volo-042", "oro", "distanza",
           "da verificare: percorso dichiarato di 503 km non completato"),
    _claim("volo-058", "oro", "distanza",
           "da verificare: percorso dichiarato di 517 km non completato, 2h53m di volo"),
]
