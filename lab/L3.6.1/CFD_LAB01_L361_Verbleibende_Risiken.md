# CFD-LAB-01 L3.6.1 · Priorisierte verbleibende Risiken

**Stand 16.11.2026 · L4 bleibt gesperrt**

| Priorität | Risiko im erreichten Stand | Noch erforderlicher Beleg |
| --- | --- | --- |
| P0 | Fallmanifest, Broker, Aktor, Dienstproben und Ledger laufen unter derselben administrativen Kontrolle. Konsistent umgeschriebene Ereignisse oder gemeinsame Fehler können lokale Konsistenzchecks überstehen. | Getrennte Vertrauensdomänen, vorab fixierte Eingaben, abgleichbare Zeitbasis, bindende Herkunftsnachweise und unabhängige Erhebung von Wirkung und Auftragsstatus. |
| P0 | Nur D5.1 wird aus nativen Simulationsereignissen gespeist. Lokaler Stopp und Schlüsselprüfung sind modelliert. Die vollständigen D1–D6-, Betreiber- und R5-Belege fehlen. | Separat abgenommene Ende-zu-Ende-Pfade für reale Rollen, Stopp, Ausfall, Reset und menschliche Einzelfreigabe. Gleichwertige technische Sicherheitsgrenzen für alle Arme. |
| P0 | Die Zulassung kennt nur bereits angekündigte Aufträge. Der Test belegt weiterhin mögliche irreversible Verluste durch später eintreffende essenzielle Arbeit. | Verbindliche Folgenanalyse für verspätete Ankündigung, betriebliche Fristdefinition, gemessene Nachweisbarkeit eines Eingriffsabbruchs und dokumentierte Restfreigabe durch Dienstverantwortliche. |
| P1 | Ein bereits versandter Aktionsantrag wird nach frischer Kontextänderung neu bewertet. Eine aktive Lease endet über ihren Timer. Mehrfachaktionen und zeitnahe Aufhebung wurden nicht übernommen. | Reproduzierbare begrenzte Rücknahme bei bestätigter Evidenz, auch bei verzögerten und widersprüchlichen Beobachtungen. Grenzwerte je Dienst mit unabhängiger Messung. |
| P1 | Die Caps im Dienstprofil sind Entwicklungsannahmen. Das Ereignismodell setzt Abschnitte zwischen geplanten Ticks als stückweise konstant an. | Betriebliche SLOs, Fristen und explizit akzeptierte Verluste vorab festlegen. Messlücken, Schwankungen der Probe und Drift mit unabhängiger Zeitauflösung validieren. |
| P1 | Kausale Aussagen über vergleichende Wirkung hängen vom öffentlichen Fallplan und der adaptiven Auslöseregel ab. Die 72 Kreuzkombinationen stammen aus bekannten Familien. | Gegenprüfung mit vorab festgelegtem Budget, Zuweisung und getrennten adaptiven Gesamt- und kontrollierten Sensitivitätsanalysen. Spätere unabhängige Fallsammlung mit Verwahrung außerhalb der Entwicklungsrunde. |
| P2 | Frontier-Zugänge, Laufkosten, Ausführungslatenzen und R5-Praxis wurden in dieser Revision nicht gemessen. | Eigenständige Freigabe realer Modellzugänge sowie kalibrierter R0–R5-Protokolle und menschlicher Einzelfreigaben durch verantwortliche Stellen. |

Ein lokaler PASS bezieht sich auf die im Paket dokumentierten Entwicklungsbedingungen. Die externe Gegenprüfung der revidierten Belegkette und die formale L4-Entscheidung sind offen. [Änderungsnachweis](CFD_LAB01_L361_Technischer_Aenderungsnachweis.md)
