# Review- und Release-Stoppkriterien · v0.3.3-pre

**Ziel:** Nachvollziehbar entscheiden, wann die Manuskriptprüfung abgeschlossen ist, ohne wesentliche Einwände zu übergehen oder durch wiederholte offene Prüfaufträge eine endlose Revisionsschleife zu erzeugen.

## Drei Klassen neuer Hinweise

| Klasse | Definition | Handlung |
| --- | --- | --- |
| **A · Veröffentlichungsblocker** | Nachweislich falsche wesentliche Aussage, nicht aufgelöste private/sicherheitsrelevante Inhalte, fehlende Rechte/Lizenz, unzutreffende Reproduktionsbehauptung | Vor Publikation beheben; konkrete Quelle/Datei/Prüfschritt nennen |
| **B · notwendige Präzisierung** | Belegter, aber abgrenzbarer Sach- oder Quellenfehler mit Einfluss auf die Interpretation | Eng begrenzte Korrektur, Delta und Prüfumfang dokumentieren |
| **C · Forschungs-Backlog** | Neue Hypothese, neue mögliche Gegenprobe, zusätzliche Vergleichsarme, redaktionelle Präferenz ohne falsche Tatsachenaussage | Transparent erfassen und später untersuchen; kein automatischer Neustart der Manuskriptrevision |

## Abschlussregel für den Forschungsessay

- Version und SHA-256 vor jeder Abschlussentscheidung fixieren; nach einer Änderung die geänderte Fassung nicht als bereits freigegeben bezeichnen.
- Jeder neue Befund benötigt **konkrete Fundstelle, Beleg und Aussage zur Materialität**. Bloße neue Ideen blockieren die Veröffentlichung eines ausdrücklich ergebnisoffenen Forschungsessays nicht.
- Aussagegrenzen, vor allem keine reale CFD-Wirksamkeit, synthetische Testdaten und L4 NO-GO, müssen erhalten bleiben.
- Eine positive KI-Review-Empfehlung ist hilfreich, **keine** notwendige rechtliche oder wissenschaftliche Kollektivabstimmung. Die menschliche Herausgeberschaft entscheidet nach dokumentierter Prüfung.

## Harte Gates für den öffentlichen GitHub-Release

1. Festgelegte öffentliche Dateiliste; private Ausgangsarchive separat halten oder bewusst nach eigener Prüfung freigeben.
2. Rechte und Lizenz für jedes Veröffentlichungsgut (Text, Code, Daten, Third-Party, KI-Ausgaben) dokumentieren.
3. Manuelle Sicherheits-, Datenschutz- und Inhaltsprüfung einschließlich verschachtelter Archive und Referenzprotokolle abschließen.
4. Vertraulicher Security-Kontakt eingerichtet, dokumentiert und getestet.
5. Exakt **öffentlichen** Bestand aus frischem Verzeichnis mit Prüfsummen, Links, Reproduktionsanleitung und relevanten Tests prüfen; Abweichungen dokumentieren.
6. Verantwortlicher menschlicher Sign-off mit Datum, Versionsbezeichnung, Git-Tag, Asset-Hash und ggf. archivierter DOI. Erst dann öffentliche URL im Essay setzen.

**Diese Datei hebt keinen Blocker auf und erteilt keine Veröffentlichungsgenehmigung.** L4 bleibt unabhängig davon NO-GO.
