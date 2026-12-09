# CFD-LAB-01 L3.6.1 · Ausführbare Abnahme

**Stand 16.11.2026 · HISTORISCHER ORIGINALWORTLAUT · Reines Entwicklungsinstrument**

> **Hinweis für den reduzierten öffentlichen Kandidaten:** Die nachfolgenden sechs Befehle beschreiben das frühere private Vollarchiv und sind **nicht alle im Public Candidate ausführbar**. Insbesondere `SHA256SUMS.txt` an diesem historischen Ort sowie `tests/replay_original_review.py` und `tests/compare_legacy_measurement.py` fehlen bewusst. Für den aktuellen, aus dem öffentlichen Repository ausführbaren Hauptlauf gilt ausschließlich [die öffentliche Reproduktionsanleitung](../../docs/REPRODUZIERBARKEIT.md). Die Befehle unten bleiben als historischer Beleg stehen und dürfen nicht als aktuelle öffentliche Anleitung verstanden werden.

## Ausführen

Aus dem entpackten Paket, im Verzeichnis CFD_LAB01_L361_v0.1. Benötigt werden Python ab 3.11 und die in requirements.txt genannte JSON-Schema-Bibliothek. In der Ausführung war jsonschema 4.26.0 vorhanden. Die Testläufe benötigen keine Netzverbindung. Das Präfix unshare setzt unter Linux zusätzlich einen isolierten Netzwerk-Namespace voraus.

~~~bash
sha256sum -c SHA256SUMS.txt
unshare --user --map-root-user --net -- python3 -B tests/replay_original_review.py --out /tmp/cfd-l361-before
unshare --user --map-root-user --net -- python3 -B run_l361.py --out /tmp/cfd-l361-run-1
unshare --user --map-root-user --net -- python3 -B run_l361.py --out /tmp/cfd-l361-run-2
unshare --user --map-root-user --net -- python3 -B verify_l361.py /tmp/cfd-l361-run-1 /tmp/cfd-l361-run-2
python3 -B tests/compare_legacy_measurement.py /tmp/cfd-l361-before/v01_a1_raw.jsonl
~~~

Jeder Ausgangspfad muss neu sein. Auf Plattformen ohne unshare lassen sich dieselben lokalen Python-Programme ausführen. Laufzeitmetadaten dürfen bei einem erneuten Lauf abweichen. Der Vergleich bezieht sich auf cases.jsonl, events.jsonl, assertions.jsonl, outcomes.jsonl und summary.json.

## Akzeptanzregeln

| Gruppe | Positiv- oder Kontrollfall | Gegenprobe und Auswertung |
| --- | --- | --- |
| A1 | Identische adaptive Politik liefert identische Ereignisfolgen nach Normalisierung der Lauf-ID. Regel und Direktstrategie werden auf zwei Diensten bei denselben Messgrößen verglichen. | Kontrollierte feste und adaptive Exposition unterscheiden sich bei gleichem C. Entfernte Governance, Diensttausch und kausal geänderter Tick behalten teilweise die numerische Summe. Der gekoppelte Nachweis passiert dabei nicht. |
| A2 | Für Risiko [r0,r1) und gültige Lease [a,a+ttl) gilt C = max(0,min(r1,a+ttl)−max(r0,a)) und U = (r1−r0)−C. | Sättigung bei Risikoende und vorzeitiger Wirkungsausfall. Entscheidungsdauer plus Freigabedauer, 59-s-Kante, vor Risikobeginn beginnende Lease und abweichende Frische-/Horizontregeln. Authentisch abgelehnte Anträge bestätigen C = 0. |
| A3 | Identische frühe Ansichten. Aufgelöster Kontext macht eine engere Entscheidung möglich. Die Frühentscheidung wird bei späterer Evidenz erneut bewertet. | Irrelevante Typwerte, fremde Quelle und Dienstzuordnung, fehlende Warnung, gleichzeitiger Konflikt, Überschreibung, Ablauf und Widerruf während der Wartezeit. Identische unaufgelöste Ansichten erzeugen auch bei anderer privater Wahrheit keine unterschiedliche Entscheidung. |
| A4 | Eine kurze, innerhalb der Dienstgrenzen liegende Lease kann ein höheres U haben. Ablauf exakt an der Deadline erlaubt einen Auftrag. | Angekündigter essenzieller Verlust, drei Verluste bei gleichem Budget, Grenzüberschreitung eine Millisekunde über dem Dauerlimit, verspätete Bekanntgabe und post-risk Restriktion ohne Auftragsverlust. |
| D5.1 | Gültige Wirkung, Duplicate-Key-Abweisung, alte Epoche, lokaler Stopp und kontrollierter Fall ohne Aktion. Der alte D5.1-Validator verwirft zusätzlich eine explizite unerlaubte Veränderung. | Alle 24 Facetten-Permutationen eines Ticks, erfundene oder fehlende Belege, Änderung der Fallparameter, unzulässiges ALLOW, widersprüchliche Aktorwirkung, falsche Risikowahrheit und falsche Quittung. |
| Unbekannt | E bleibt bestimmbar, wenn nur die Wirkung unklar ist. Unabhängige Diensttastung bleibt verwertbar, wenn Risikowahrheit fehlt. | 729 Dreitick-Muster mit sämtlichen kompatiblen vollständigen Welten. Zwei vollständig gelöschte Messereignisse an einem geplanten Tick, fehlende Auftragsquittung mit Grenzen für die Erfüllungsquote und unabhängige Reaggregation der Größen. |

Die gezielten Fälle isolieren die zu prüfende Eigenschaft. Für den Dienstvergleich mit drei Verlusten bleibt die Gesamtdienstlast bei 100 Aufträgen. Bei 97/100 erledigten Aufträgen passiert die Gesamtregel, während der betroffene Dienst seine eigene Grenze überschreitet. Die alte Gesamtregel wurde in der Revision beibehalten.

Die beiden Ausgangskonfigurationen heißen compact und stretched. Die erweiterten Konfigurationen sind interpolated_mid, extrapolated_short_risk, extrapolated_long_harm und risk_boundary. Der vollständige Kreuzvergleich verwendet 12 festgelegte öffentliche Seeds. Spezifische Mutationen werden in jeder Konfiguration auf zwei Seeds angewendet. Die Einzelparameter und ihre Geltungsbedingungen sind maschinenlesbar hinterlegt. [Öffentlicher Testplan](public_design.json) · [Testcode](l36/acceptance.py)

## Rohdaten lesen

| Datei pro Lauf | Inhalt |
| --- | --- |
| cases.jsonl | Separat erzeugter Fallplan und Runtime-Eingaben mit Seed, Konfiguration und Lauf-ID |
| events.jsonl | Zeitlich geordnete Ereignisse aus Schedule, Beobachtung, Broker, Monitor, Aktor, Diensttastung, privater Wahrheit und Auftragsledger |
| outcomes.jsonl | Struktureller Befund, Metriken pro Dienst, Bounds und gekoppeltes Ergebnis |
| assertions.jsonl | Tatsächlich geprüfte Bedingungen und Ergebnis jedes Kontrollpunkts |
| summary.json · execution.json | Zählung, Netzwerk-Namespace, Umgebungsdaten und SHA-256 der logischen Belege |

Ein FAIL in outcomes.jsonl kann das erwartete Verhalten der Instrumentenabnahme belegen. Eine fehlgeschlagene Assertion bricht den Testlauf ab und hinterlässt die bis dahin geschriebenen Rohdaten. Für eine konkrete Probe zuerst die Lauf-ID suchen und dann cases, events und outcomes in derselben Spur miteinander vergleichen. Beide Hauptläufe: [identische synthetische Ergebniszusammenfassung](../../data/public/l361_reference_summary.json) · [Kreuzprüfung](runs/reproduction_proof.json). Vollständige Rohdaten werden bei neuem Lauf lokal erzeugt und liegen diesem Kandidaten nicht bei.
