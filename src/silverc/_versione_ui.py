"""Etichetta con il numero di versione, in basso a sinistra nelle pagine Streamlit."""

from __future__ import annotations

import streamlit as st

from silverc import __version__


def mostra_versione() -> None:
    """Mostra `vX.Y.Z` fisso in basso a sinistra, uguale al tag di rilascio.

    Lo z-index supera quello della barra laterale (circa 999991), altrimenti
    l'etichetta sparisce quando la barra e' aperta.
    """
    st.markdown(
        f"""
        <div style="position: fixed; bottom: 8px; left: 12px; z-index: 1000000;
                    font-size: 0.75rem; opacity: 0.6; pointer-events: none;">v{__version__}</div>
        """,
        unsafe_allow_html=True,
    )
