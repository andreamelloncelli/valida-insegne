# Changelog

Formato: [Keep a Changelog](https://keepachangelog.com/it/1.1.0/). Versionamento semantico.

## [0.2.1] - 2026-12-19

### Fixed
- L'etichetta con il numero di versione spariva quando si apriva la barra laterale, perche' finiva sotto di essa. Ora resta visibile sopra la barra, in basso a sinistra.

## [0.2.0] - 2026-12-19

### Added
- Il numero di versione compare in basso a sinistra in tutte le pagine dell'interfaccia web e con `silverc --version`. Corrisponde al tag di rilascio `vX.Y.Z`.
- Test di consistenza fra `__version__` e `pyproject.toml`.

### Changed
- La stima automatica dello sgancio riconosce ora il distacco dal traino anche quando il calo di quota e' piccolo, dai segnali di un traino in salita, un calo di velocita' sul suolo, l'inizio della virata e un calo di quota di almeno 10 m. La ricerca copre solo il tratto fra il decollo e il punto trovato dalla regola del calo di 50 m, perche' virata e salita si ripetono all'ingresso in termica. Dove i segnali mancano resta la regola del calo di 50 m.
- Le soglie del nuovo riconoscimento sono in `AnalysisParams` (`release_signal_*`).

### Fixed
- Sgancio stimato troppo tardi, dopo una salita successiva al distacco, quando il distacco lasciava un calo di quota sotto i 50 m. La stima in ritardo accorciava la distanza dallo sgancio e poteva far risultare non soddisfatta la prova dei 50 km.
- Sgancio stimato a oltre un chilometro dal punto reale, con conseguente distanza, durata e guadagno di quota calcolati da un punto sbagliato.
