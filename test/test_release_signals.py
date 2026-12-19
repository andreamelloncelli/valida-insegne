"""Sgancio riconosciuto dai segnali del traino quando il calo di quota e' piccolo."""

from __future__ import annotations

import math

from igc_builder import IGCBuilder, offset_lat, offset_lon
from silverc.analysis import analyse
from silverc.igc import parse_igc

LAT0, LON0 = 45.80, 8.77
GROUND = 250
STILL_S = 70
TOW_S = 400
RELEASE_S = STILL_S + TOW_S
TOW_TOP = GROUND + 3 * TOW_S


class _Track:
    """Traccia a 1 Hz: posizione integrata da velocita' e rotta."""

    def __init__(self) -> None:
        self.builder = IGCBuilder()
        self.t = 0
        self.x = 0.0
        self.y = 0.0

    def fix(self, alt: float) -> None:
        lat = offset_lat(LAT0, self.y)
        lon = offset_lon(LON0, LAT0, self.x)
        self.builder.fix(36000 + self.t, lat, lon, round(alt))
        self.t += 1

    def move(self, speed_ms: float, heading_deg: float, alt: float) -> None:
        rad = math.radians(heading_deg)
        self.x += speed_ms * math.sin(rad)
        self.y += speed_ms * math.cos(rad)
        self.fix(alt)


def _build(path, *, with_release_signals: bool):
    track = _Track()
    for _ in range(STILL_S):
        track.fix(GROUND)
    alt = float(GROUND)
    for _ in range(TOW_S):
        alt += 3.0
        track.move(36.0, 0.0, alt)
    if with_release_signals:
        # Distacco: giro completo di 30 s a velocita' ridotta, con un calo di
        # quota di 16 m. Poi volo rettilineo con una discesa lenta che resta
        # sotto i 50 m dal massimo, quindi una termica che supera il massimo.
        for k in range(30):
            alt -= 1.6 if k < 10 else -0.4
            track.move(28.0, k * 12.0, alt)
        for _ in range(40):
            alt -= 0.6
            track.move(28.0, 0.0, alt)
        for k in range(200):
            alt += 2.5
            track.move(24.0, (k * 12.0) % 360, alt)
        for _ in range(80):
            alt -= 1.0
            track.move(30.0, 90.0, alt)
    else:
        # Traino con una virata dolce a velocita' costante e poi un calo netto.
        for k in range(60):
            track.move(36.0, k * 1.0, alt + 3.0 * (k + 1))
        alt += 180
        for _ in range(80):
            alt -= 1.0
            track.move(30.0, 90.0, alt)
    for _ in range(200):
        track.move(30.0, 90.0, alt)
    track.builder.write(path)
    return parse_igc(path)


def _seconds(moment) -> int:
    return moment.hour * 3600 + moment.minute * 60 + moment.second - 36000


def test_release_found_when_drop_is_below_threshold(tmp_path):
    analysis = analyse(_build(tmp_path / "a.igc", with_release_signals=True))

    assert abs(_seconds(analysis.release.time) - RELEASE_S) <= 10
    assert analysis.release_confidence == "alta"


def test_drop_threshold_still_used_without_tow_signals(tmp_path):
    analysis = analyse(_build(tmp_path / "b.igc", with_release_signals=False))

    # Nessun calo di velocita' al distacco: resta la regola del calo di quota,
    # cioe' il massimo seguito da una discesa di 50 m.
    peak = RELEASE_S + 60
    assert abs(_seconds(analysis.release.time) - peak) <= 10
