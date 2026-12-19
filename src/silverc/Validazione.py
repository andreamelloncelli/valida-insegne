"""Interfaccia Streamlit per la validazione di file IGC.

Il file caricato viene scritto in un file temporaneo solo per la durata
dell'elaborazione e cancellato subito dopo: non viene mai persistito.
"""

from __future__ import annotations

import tempfile
from pathlib import Path

import streamlit as st

from silverc._versione_ui import mostra_versione
from silverc.analysis import analyse, parse_release_time
from silverc.calibration import CalibrationError, parse_calibration
from silverc.documentation import RecorderKind
from silverc.igc import IGCParseError, parse_igc
from silverc.report import render
from silverc.rules import BADGES
from silverc.validator import Verdict, validate_badge

_MARKS = {
    Verdict.PASS: "✅",
    Verdict.FAIL: "❌",
    Verdict.MARGINAL: "⚠️",
    Verdict.UNDETERMINED: "❔",
}

st.set_page_config(page_title="Validatore insegne FAI", page_icon="🪂")
st.title("Validatore insegne FAI da file IGC")
st.caption("Il file caricato non viene salvato: resta in memoria/temporanea solo per l'analisi.")
mostra_versione()

badge = st.selectbox("Insegna da verificare", options=sorted(BADGES), index=sorted(BADGES).index("argento"))
_RECORDER_OPTIONS = {
    "Ricava dal file": None,
    RecorderKind.FLIGHT_RECORDER.value: RecorderKind.FLIGHT_RECORDER,
    RecorderKind.POSITION_RECORDER.value: RecorderKind.POSITION_RECORDER,
}
recorder_choice = st.selectbox(
    "Registratore di volo",
    options=list(_RECORDER_OPTIONS),
    help="Flight Recorder approvato IGC o Position Recorder approvato dalla NAC "
    "(SC3 §2.2.6a).",
)
calibrated = st.checkbox(
    "Il registratore ha dati di taratura barometrica",
    help="Senza taratura si usa la quota GNSS con un margine di 100 m su tutti i "
    "requisiti di quota (SC3 §2.4.6a, §2.4.3c).",
)
release_input = st.text_input(
    "Orario di sgancio (UTC, HH:MM:SS)",
    help="L'IGC non registra lo sgancio: se lasciato vuoto viene stimato dalla "
    "traccia. Indicarlo quando la stima ha confidenza bassa (SC3 §2.4.2a).",
)
calibration_file = st.file_uploader(
    "Tabella di taratura (CSV: quota indicata, quota vera in metri)",
    type=["csv", "txt"],
    help="Dal certificato di taratura (SC3 §4.4.2e): corregge la quota barometrica "
    "(§2.4.3a) e implica i dati di taratura.",
)
motorglider = st.checkbox(
    "Aliante con motore",
    help="Lo sgancio può essere lo spegnimento del motore e le prove finiscono al suo "
    "avvio (SC3 §1.2.8, §1.3.2c). Serve la registrazione ENL o MOP (§2.4.7).",
)
internet_declaration = st.checkbox(
    "Dichiarazione via internet",
    help="Se ammessa dalla NAC sostituisce quella del registratore (SC3 §2.3a); va "
    "allegata alla richiesta.",
)
use_gnss_altitude = st.checkbox("Usa la quota GNSS invece di quella barometrica (con penalizzazione)")

uploaded_file = st.file_uploader("Carica un file IGC", type=["igc"])

if uploaded_file is not None:
    with tempfile.TemporaryDirectory() as tmp_dir:
        tmp_path = Path(tmp_dir) / uploaded_file.name
        tmp_path.write_bytes(uploaded_file.getvalue())

        try:
            flight = parse_igc(tmp_path)
        except IGCParseError as exc:
            st.error(f"Errore: {exc}")
        else:
            release_time = None
            if release_input.strip():
                try:
                    release_time = parse_release_time(release_input, flight)
                except ValueError as exc:
                    st.error(f"Errore: {exc}")
                    st.stop()
            calibration = None
            if calibration_file is not None:
                try:
                    calibration = parse_calibration(
                        calibration_file.getvalue().decode("utf-8-sig")
                    )
                except (CalibrationError, UnicodeDecodeError) as exc:
                    st.error(f"Errore nella tabella di taratura: {exc}")
                    st.stop()
            analysis = analyse(
                flight,
                release_time=release_time,
                use_gnss_altitude=use_gnss_altitude,
                recorder_kind=_RECORDER_OPTIONS[recorder_choice],
                calibrated=calibrated,
                motorglider=motorglider,
                calibration=calibration,
            )
            report = validate_badge(
                flight, analysis, BADGES[badge], internet_declaration=internet_declaration
            )

            satisfied = len(report.satisfied)
            if report.complete:
                st.success(f"Insegna d'{badge} raggiunta: tutte e tre le prove soddisfatte.")
            elif satisfied:
                st.warning(
                    f"Insegna d'{badge} non raggiunta con questo volo: "
                    f"{satisfied} prove su 3 soddisfatte. Le restanti possono "
                    "essere ottenute in voli diversi."
                )
            else:
                st.error(f"Insegna d'{badge}: nessuna delle tre prove è soddisfatta.")

            st.subheader("Esito delle singole prove")
            for requirement, column in zip(report.requirements, st.columns(3)):
                with column:
                    st.metric(
                        label=requirement.code.capitalize(),
                        value=requirement.measured,
                        delta=f"{_MARKS[requirement.verdict]} {requirement.verdict.value}",
                        delta_color="off",
                    )
                    st.caption(f"richiesto: {requirement.required}")

            for requirement in report.requirements:
                with st.expander(
                    f"{_MARKS[requirement.verdict]} {requirement.title} — "
                    f"{requirement.verdict.value}",
                    expanded=requirement.verdict is not Verdict.PASS,
                ):
                    st.markdown(
                        f"**Misurato:** {requirement.measured}  \n"
                        f"**Richiesto:** {requirement.required}"
                    )
                    st.markdown("**Come è stato verificato**")
                    st.markdown("\n".join(f"- {m}" for m in requirement.method))
                    st.markdown("**Motivazione dell'esito**")
                    st.markdown("\n".join(f"- {r}" for r in requirement.reasons))

            st.subheader("Documentazione del file IGC")
            if analysis.recorder is not None:
                recorder = analysis.recorder
                st.markdown(
                    f"**Registratore:** {recorder.kind.value} — costruttore "
                    f"`{recorder.manufacturer}`, modello `{recorder.model}`, hardware "
                    f"`{recorder.hardware}` ({recorder.source})"
                )
                st.markdown("\n".join(f"- {r}" for r in recorder.reasons))
            for doc in report.documentation:
                mark = "❔" if doc.ok is None else ("✅" if doc.ok else "❌")
                st.markdown(f"{mark} **{doc.label}:** {doc.value} — {doc.reason}")

            if report.warnings:
                st.subheader("Avvertenze")
                for warning in report.warnings:
                    st.warning(warning)

            with st.expander("Report completo"):
                st.text(render(report))
