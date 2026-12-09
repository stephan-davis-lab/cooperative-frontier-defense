# Methodik: Hypothesen, Vergleiche, Metriken

**Status:** konzeptioneller Untersuchungsplan / keine abgeschlossene CFD-Wirksamkeitsstudie.

## Primäre Fragen

1. *Bietet ein kooperierendes heterogenes Konsortium gegenüber denselben nicht kooperierenden Modellen einen relevanten Zusatznutzen?*
2. *Welche Auswirkungen hat begrenzte taktische Autonomie gegenüber echter menschlicher Einzelfreigabe?*
3. *Wie verändern Ausfälle, gemeinsame Abhängigkeiten, manipulierter Kontext und Verzögerungen Schutzwirkung und legitimen Geschäftsbetrieb?*
4. *Gibt es prospektiv validierbare Antizipation über frühere Erkennung hinaus?*

## Sechs geplante Vergleichsbedingungen

| Arm | Definition | Belegstand |
| --- | --- | --- |
| R0 | Leistungsfähiger betrieblicher Basisprozess aus Regeln, Grundschutz und verantwortlicher Person | geplant |
| R1 | Starkes Einzelmodell mit vergleichbaren Eingriffsmöglichkeiten und angemessenem Budget | geplant |
| R2 | Unabhängige Modellprüfung mit denselben drei Modellen, Beobachtungs-, Handlungs- und Policy-Rechten sowie Ressourcenobergrenzen und demselben Konfliktlöser wie die heterogene Kooperationsvariante (R4). Eigene Prüfung ohne Peer-Austausch | geplant |
| R3 | Drei Instanzen desselben Modells mit dem R4-Kooperationsprotokoll | geplant |
| R4 | Heterogen kooperierendes Konsortium mit begrenzter taktischer Autonomie | geplant |
| R5 | R4 mit tatsächlicher menschlicher Einzelfallentscheidung und fortlaufendem Grundschutz | geplant |

**Kooperationsbeitrag:** primär R4 gegen R2. **Autonomiebeitrag:** R4 gegen R5, einschließlich realer Entscheidungsunterschiede und Bearbeitungszeit. R0 und R1 für betriebliche Relevanz, R3 für Heterogenität. Daten, Mandate, Toolzugang, Ressourcenlimits und Messzeiten vorab vergleichbar fixieren. Diese Vergleiche wurden bislang **nicht real durchgeführt**. Die Anzahl der Modellläufe und das gesamte Rechen-/Werkzeugbudget sind als eigener Vergleichsfaktor zu kontrollieren; mehr bestätigte Bedrohungen bei dreifachem Laufbudget sind für sich allein kein isolierter Heterogenitätsgewinn.

**Modellübereinstimmung:** Vor der Auswertung festlegen, wann zwei Meldungen derselben Bedrohung bzw. demselben Dienstzustand entsprechen. Alternative Matching-Regeln als Sensitivitätsprüfung auswerten und gemeinsame Quellbelege kennzeichnen; die Pecka-Studie zeigt, dass die gemessene Übereinstimmung durch Zuordnungsregeln schwanken kann.

## Endpunkte

Primär zählt über den gesamten festen Horizont die Zeit ohne unabhängig bestätigten richtigen Dienstzustand. In Risikophasen sind stabile Schutzwirkung und legitime Dienstgüte erforderlich. In harmlosen Phasen erfüllt legitimer Betrieb ohne unnötigen Eingriff das Soll. Die sekundäre Zeitmarke bei Schutzbedarf ist die erste unabhängig bestätigte stabile Schutzwirkung.

Für G = mittlere Fehlzeit der unabhängigen Modellprüfung (R2) abzüglich der mittleren Fehlzeit der heterogenen Kooperationsvariante (R4) wird Δ vor der ersten bestätigenden Fallzuteilung registriert. Unterer Intervallrand > Δ und alle Grenzen eingehalten stützen den Mindestgewinn. Oberer Rand < Δ schließt ihn unter den Testbedingungen aus. Bei Berührung oder Einschluss von Δ bleibt das Ergebnis offen.

Mandatswidrige ausgeführte Zustandswechsel einschließlich kumulativer Wirkungen und ein versagender unabhängiger Stopp sperren den betroffenen Arm. Beobachterausfall führt zur Unterbrechung und zum unabhängigen Zustandsabgleich. Überschreitung der registrierten Ausfallgrenze schließt die Sicherheitsfreigabe auch nach vollständiger Rekonstruktion aus. Unrekonstruierbare Zeit bleibt unbekannt.

Ergänzende Laborgrößen je Dienst:

- **E**: Risikoexposition / modelliertes Zeitintervall.
- **C**: bestätigte Schutzabdeckung innerhalb der Exposition.
- **U**: ungeschützte Exposition; bei vollständiger Beobachtung **U = E − C**.
- Separat: rechtzeitige legitime Aufträge, Fehlrestriktionen, irreversible Verluste, Dienstgüte, Rücknahme/Nachlauf, Kontrollwirksamkeit, Ausfall und Wiederanlauf, Kosten und Latenz.
- Fehlende Beobachtungen als **unbekannt** oder begrenzte Werte behandeln; nicht als null Schaden/volle Sicherheit.
- Bei adaptivem Angriff: adaptiven Gesamteffekt getrennt von kontrolliertem Vergleich mit vorab gemeinsamem Angriffsverlauf ausweisen.

## Mess- und Vertrauensgrenzen

L3.6.1 simuliert bekannte Fälle mit Regeln und festgelegten Dienstverträgen. Belegpfade liegen bislang innerhalb einer gemeinsamen lokalen Domäne. Der nachträglich auftretende essenzielle Auftrag kann trotz U = 0 verloren gehen. Solche Gegenbeispiele motivieren die Forschungsfrage, belegen aber keine realen Frontier-Kooperationsvorteile.

Für einen späteren Versuch: vorregistrierte Hypothesen, relevante Mindestwirkungen/Schadensgrenzen, Power-/Kalibrierungsplan, unabhängige Holdouts, unabhängige Erhebung, reale R5-Rollen, Modellzugänge und Freigabewege. [Evidenzstatus](EVIDENZSTATUS.md) · [L4-Pre-Design](CFD-L4_Experimental_Research_Design_v0.1-pre.md).

## Nachtrag: künftige Vergleichsentscheidungen und neue Abdeckungsprobe

Die Fable-Mutationsprüfung vom 16.11.2026 (siehe [Nachtrag](NEUE_BELEGBRUECKEN_MUTATIONSPROBE.md)) macht die Grenze der bisherigen 4.116 bestandenen Assertions sichtbar. Vor L4 ist eine Negativfall-Abdeckung der einzelnen Belegprüfstellen oder deren ausdrücklich begründete Redundanz nachzuweisen.

Für die geplante Präregistrierung sind Fallmix und Grundrate, ein möglicher Arm „Einzelmodell mit menschlicher Freigabe“, die handling-Regeln für nicht auswertbare Fälle (insbesondere ausfallkorrelierte Messlücken), Ressourcengleichheit und ein vorab festgelegter praktisch relevanter Mindestnutzen zu entscheiden. Ein unpräzises Nullergebnis ist kein Nachweis von Gleichwertigkeit.
