# Evidenzstatus für den gemeinsamen Prüfkandidaten v0.4.5-pre-r2

> Historischer, datierter Forschungsstand; Aussagen zu damals offenen Publikationsgates beziehen sich auf diesen Stand. Aktuelle Veröffentlichungsmetadaten: [Freigabe-Gates](RELEASE_GATES.md).

**Stand 20. November 2026.** Die folgende Tabelle dokumentiert den synthetischen Instrumentenstand und frühere historische Befunde vom 16./17. November. Die konkrete technische Wiederholung des integrierten Prüfkandidaten wird mit Archivhash im zugehörigen Abnahmeprotokoll dokumentiert. Das L4-Pre-Design ist ein Forschungsentwurf. Die operative Wirkungsprüfung und eine abschließende Präregistrierung stehen aus.

| Aussage | Status | Einordnung / Bezug |
| --- | --- | --- |
| Reproduzierbare synthetische L3.6.1-Abnahme | **Reproduziert** | Zwei getrennte Hauptläufe mit jeweils 3.555 Fällen, 4.116 bestandenen Assertions und 478.471 Ereignissen; maßgebliche logische Dateien bytegleich. |
| Archivintegrität L3.6.1 | **Geprüft** | 76/76 manifestierte Dateien des **privat aufbewahrten Originalarchivs** laut früherer Prüfung; dieses ZIP und sein Manifest sind **nicht im öffentlichen Kandidaten enthalten**. Der aktuelle Public Candidate besitzt ein **eigenes** Prüfsummenmanifest und reproduzierbare Hauptläufe. |
| Das Messinstrument kann in den definierten Testfällen Widersprüche und Geschäftsverluste erkennen | **Für ausgewählte synthetische Fälle geprüft** | Geltung eingeschränkt auf diese Fallfamilien, Regeln, Metriken, Laufumgebung. |
| Auswertungs- und Wirkungsbelege sind unabhängig von der entwickelnden Vertrauensdomäne | **Nicht nachgewiesen** | Wesentliche Datenpfade unter derselben lokalen Prozess-/Administrationsdomäne. |
| Vollständige integrierte D1–D6-Kontrollkette | **Nicht nachgewiesen** | D5.1 nur teilweise nativ verbunden; weitere Ebenen offen. |
| Vergleich R0–R5 mit tatsächlichen Frontier-Modellen | **Nicht durchgeführt** | Null Frontier-Modellaufrufe in L3.6.1; keine wirksame Vergleichsstudie. |
| Menschliche R5-Einzelfreigaben | **Nicht durchgeführt** | Null echte menschliche Freigaben, modellierte Wartezeit ist kein Ersatz. |
| Reale operative Schutzwirkung, Kooperation, Autonomiegewinn | **Offene Forschungsfragen** | Daraus folgt kein Erfolgsanspruch von CFD. |
| Betriebssicherheit und Widerstandsfähigkeit Offline-/Hybridarchitekturen | **Offene Forschungsfragen** | Kein realer Vergleich dieser Betriebsformen. |
| L4-Forschungsfreigabe | **NO-GO** | Externe Belegkette, unabhängige Fälle, Rechte, Ressourcen, R5-Prozess und Vorabregistrierung offen. |

**Wichtig:** Einzelne „FAIL“-Urteile der simulierten Fallprüfung sind erwartete Negativtests und keine fehlgeschlagenen Test-Assertions.

Primärnachweise: `lab/L3.6.1/CFD_LAB01_L361_CHECKPOINT_aktuell.md`, `lab/L3.6.1/CFD_LAB01_L361_Technischer_Aenderungsnachweis.md`, `lab/L3.6.1/CFD_LAB01_L361_Verbleibende_Risiken.md`, unabhängige Nachprüfung. Keine weitergehende Wirksamkeitsaussage aus diesen Zahlen ableiten.

## Ergänzung vom 17. November 2026: Mutationsabdeckung

Fables letzte Gegenprüfung weist für `l36/evidence_bridge.py` eine begrenzte Abdeckung der Prüfungskontrollen nach: 47 von 64 Prüfstellen lassen sich in einer gemeinsamen Stummschaltungsprobe ohne Änderung der Abnahme entfernen. Dies ist ein **Testabdeckungsrisiko vor L4**, kein direkt nachgewiesener Instrumentenfehler und kein operativer Wirksamkeitsnachweis. Details und Belege: [Mutationsnachtrag](NEUE_BELEGBRUECKEN_MUTATIONSPROBE.md).
