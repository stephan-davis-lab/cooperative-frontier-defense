# Nachtrag: Mutationsabdeckung der L3.6.1-Belegbrücke

**Quelle:** Claude Fable 5.2, Abschlussgegenprüfung vom 16.11.2026, mit ausführbaren Prüfhilfen und Rohergebnissen in einem **nicht veröffentlichten privaten Belegpaket**. Das öffentliche Repository enthält diese Prüfhilfen nicht.

Fable untersuchte **64 Stellen** in `lab/L3.6.1/l36/evidence_bridge.py` durch testweise Stummschaltung einzelner Prüfungen (nur in Arbeitskopien): **16** Änderungen führten zum Abnahmefehler, **48** überstanden die Abnahme mit bytegleicher Ausgabe. **47** dieser 48 Stellen konnten zugleich ausgeschaltet werden, ohne dass sich die dokumentierte Abnahme änderte. Damit hält die geprüfte Abnahme in diesem eingeschränkten Sinn **17 von 64** Stellen tatsächlich fest.

**Aussagegrenze:** Kein Nachweis, dass 47 Stellen fehlerhaft, wirkungslos oder überflüssig sind. Prüfung nur dieser einen Datei, nur durch Stummschaltung, keine Änderungen an Messung, Engine oder Dienstregeln. Einzelne Bedingungen können von anderen Prüfungen redundant abgedeckt sein. Fables Skripte und Prüfprotokolle sind eigenständige Befunde eines beteiligten externen Prüfers; laut Opus-Review vom 17.11.2026 auf dem öffentlichen Code mit den privaten Originalskripten **erneut reproduziert**; ohne die Originalskripte ist die Probe aus dem öffentlichen Paket nicht selbständig wiederholbar.

**Vor L4:** Jede relevante Prüfstelle benötigt wenigstens einen auslösenden Negativfall oder eine dokumentierte Begründung, weshalb eine identische Prüfung bereits anderweitig wirksam nachgewiesen ist. Die Mutationsprobe ergänzt, ersetzt aber keine unabhängige Validitätsprüfung oder externe Beleg-/Kontrolldomäne. L4 bleibt NO-GO.
