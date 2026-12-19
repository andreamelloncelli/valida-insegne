"""Costanti regolamentari FAI Sporting Code Section 3 - Gliding, ed. 2025.

I riferimenti `§` sono ai paragrafi dello SC3 2025 (`data/FAI_SC3_2025.pdf`).
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class BadgeRules:
    """Soglie di un'insegna."""

    name: str = "argento"

    # §2.2.1a (argento), §2.2.2a (oro)
    min_distance_m: float = 50_000.0

    # §2.2.1b, §2.2.2b
    min_duration_s: int = 5 * 3600

    # §2.2.1c, §2.2.2c
    min_height_gain_m: float = 1_000.0

    # §2.2.2a: l'oro ammette i percorsi §1.4.2d-h, che salvo la linea retta
    # dallo sgancio richiedono le coordinate dichiarate (§2.3). L'argento e'
    # solo linea retta dallo sgancio (§2.2.1a).
    accepts_declared_task: bool = False

    # §2.2.1a: il fix d'arrivo d'argento dev'essere ad almeno 50 km sia dallo
    # sgancio sia dal fix d'inizio della corsa di decollo. Per l'oro la linea
    # retta (§1.4.2d) non pone la seconda condizione.
    requires_distance_from_takeoff: bool = True

    # Tabella §1.4.4: al massimo 3 punti di virata dichiarati.
    max_turnpoints: int = 3

    # SC3 §2.4.4 - perdita di quota fra partenza e arrivo. Fino a 100 km di
    # distanza il limite e' l'1% e superarlo invalida la prova; oltre i 100 km
    # il limite e' fisso e l'eccesso non invalida ma accorcia la distanza di
    # 100 volte tanto. Con la quota GNSS entrambi i limiti scendono di
    # `gnss_altitude_penalty_m`.
    loss_of_height_ratio: float = 0.01
    loss_of_height_long_course_m: float = 100_000.0
    loss_of_height_long_limit_m: float = 1_000.0
    loss_of_height_excess_factor: float = 100.0

    # Margine sulla quota GNSS (SC3 §2.4.3c, §2.4.4): si aggiunge alla soglia
    # di guadagno di quota e si toglie dai limiti di perdita di quota.
    # Obbligatorio con un Position Recorder, non dovuto con un Flight Recorder
    # approvato.
    gnss_altitude_penalty_m: float = 100.0

    # §1.2.6: zona di osservazione della virata, cilindro di 500 m oppure
    # settore a 90 gradi di raggio illimitato. §1.3.6: ogni virata raggiunta
    # solo col cilindro toglie 1 km alla distanza ufficiale.
    turnpoint_cylinder_m: float = 500.0
    sector_angle_deg: float = 90.0
    cylinder_correction_m: float = 1_000.0

    # §1.2.12: linee di partenza e d'arrivo lunghe 1 km, centrate sul punto e
    # perpendicolari alla prima o all'ultima tratta.
    start_finish_line_m: float = 1_000.0

    # §2.4.1: il registratore dev'essere impostato su almeno un fix al minuto.
    max_fix_interval_s: float = 60.0

    # Non regolamentare: soglia oltre la quale il verdetto e' MARGINAL perche'
    # l'incertezza della posizione GNSS o del sensore di quota puo' ribaltarlo.
    # Il report lo presenta come non valido per la richiesta (§4.3.4b).
    marginal_ratio: float = 0.005


@dataclass(frozen=True)
class AnalysisParams:
    """Parametri euristici dell'analisi della traccia (non regolamentari)."""

    # Velocita' verticale oltre la quale un fix e' considerato un artefatto.
    max_plausible_vertical_speed_ms: float = 25.0

    # L'aliante e' "fermo" se in `stationary_window_s` non si allontana mai
    # oltre `stationary_radius_m` dalla posizione corrente. Criterio basato
    # sullo spostamento netto e non sulla velocita' fra fix consecutivi:
    # a 1 Hz il rumore GPS produce velocita' apparenti di diversi m/s.
    stationary_radius_m: float = 40.0
    stationary_window_s: int = 60

    # Sgancio: caduta di quota sotto il massimo corrente che chiude la salita
    # al traino. Sopra la turbolenza tipica del traino, sotto la prima discesa.
    release_drop_m: float = 50.0

    # Salita al traino minima perche' l'euristica sia considerata affidabile.
    min_tow_climb_m: float = 150.0

    # Sgancio per segnali del traino: il distacco puo' produrre un calo di quota
    # di pochi metri, sotto `release_drop_m`. Si riconosce allora dal calo di
    # velocita' sul suolo e dall'inizio della virata. Tutte le soglie sono non
    # regolamentari e tarate su voli reali con traino aereo.
    # Tempo minimo dal decollo e salita minima (m/s) negli istanti precedenti.
    release_signal_min_tow_s: int = 90
    release_signal_min_climb_ms: float = 1.0
    # Velocita' minima del traino e calo minimo dopo il distacco (km/h).
    release_signal_min_speed_kmh: float = 90.0
    release_signal_speed_drop_kmh: float = 25.0
    # Rotazione minima della rotta (gradi) entro `release_signal_turn_window_s`.
    release_signal_turn_deg: float = 80.0
    release_signal_turn_window_s: int = 15
    # Calo di quota minimo (m) entro `release_signal_dip_window_s` dal distacco.
    release_signal_dip_m: float = 10.0
    release_signal_dip_window_s: int = 30
    # Il massimo di quota si cerca entro questi secondi dal distacco rilevato.
    release_signal_refine_s: int = 8

    # ENL e MOP (0-999) oltre i quali il motore e' considerato acceso. Soglie
    # non regolamentari: il criterio vero e' nel documento di approvazione del
    # registratore, che l'OO consulta (§2.4.7).
    enl_running_threshold: int = 500
    mop_running_threshold: int = 500

    # Escursione minima della quota barometrica sotto la quale il campo e'
    # considerato non compilato (loggers GPS che scrivono 00000).
    min_barometric_spread_m: int = 50

    # Sosta a terra: tratto fermo che dura almeno `stationary_window_s` oltre
    # la finestra di rilevamento, con quota entro `ground_altitude_spread_m`.
    # Esclude i blocchi di posizione del GPS in volo, brevi e con la quota
    # barometrica che cambia. Dopo una sosta il volo riprende solo se la quota
    # risale di almeno `relaunch_climb_m`; altrimenti la sosta e'
    # l'atterraggio e quel che segue e' movimentazione a terra.
    ground_altitude_spread_m: float = 30.0
    relaunch_climb_m: float = 100.0

    # Distanza massima ammessa fra l'orario di sgancio dichiarato e il fix
    # piu' vicino, oltre la quale il dato non e' considerato affidabile.
    max_release_time_mismatch_s: float = 120.0



@dataclass(frozen=True)
class RecorderRules:
    """Criteri per distinguere un Flight Recorder approvato da un Position Recorder."""

    # Codici costruttore (record A, 3 caratteri) dei produttori di Flight
    # Recorder approvati IGC: tabella "IGC-approved flight recorders -
    # manufacturer codes" della IGC GNSS FR Technical Specification, 2nd
    # edition with AL8 (2023), A2.5.6. Il codice identifica il produttore, non
    # il modello: un produttore approvato puo' avere anche dispositivi non
    # approvati, per cui serve anche il G-record e il modello va confrontato
    # con https://www.fai.org/page/igc-approved-flight-recorders
    approved_manufacturers: frozenset[str] = frozenset(
        {
            "ACT", "AVX", "CAM", "CNI", "DSX", "EWA", "FIL", "FLA", "FLY", "GCS",
            "IMI", "LGS", "LXN", "LXV", "NAV", "NKL", "NTE", "PES", "PFE", "PRT",
            "RCE", "SCH", "SDI", "TRI", "ZAN",
        }
    )

    # A2.5.6, nota 2: il prefisso X designa un dispositivo non approvato IGC
    # (XCSoar, XCTrack, app per smartphone...).
    unapproved_prefix: str = "X"

    # Valori di HFFTY che non identificano un dispositivo.
    placeholder_types: frozenset[str] = frozenset({"", "N/D", "NKN", "UNKNOWN", "NONE"})


SILVER = BadgeRules(name="argento")
GOLD = BadgeRules(
    name="oro",
    min_distance_m=300_000.0,
    min_duration_s=5 * 3600,
    min_height_gain_m=3_000.0,
    accepts_declared_task=True,
    requires_distance_from_takeoff=False,
)
BADGES = {SILVER.name: SILVER, GOLD.name: GOLD}

RULES = SILVER
PARAMS = AnalysisParams()
RECORDERS = RecorderRules()
