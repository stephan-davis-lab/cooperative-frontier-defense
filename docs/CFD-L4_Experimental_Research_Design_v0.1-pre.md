# Cooperative Frontier Defense · Experimenteller Forschungsentwurf für L4

**v0.1-pre · 19. November 2026 · Status: Forschungsentwurf, nicht ausgeführt, nicht empirisch validiert.** Der operative L4-Start ist **NO-GO**. Hypothesen und Entscheidungslogik sind zur Diskussion und Nachprüfung beschrieben. Eine verbindliche Präregistrierung steht aus. Die öffentliche Bereitstellung dieses Textes unterliegt der gemeinsamen Freigabe von Essay und Repository.

## 1. Fragestellung und Geltungsbereich

*Verbessert ein vorab definiertes Kooperationsprotokoll den unabhängig beobachteten Dienstzustand gegenüber denselben Modellen, die denselben Fall getrennt prüfen?* Die Untersuchung ist auf vorab bestimmte Fallfamilien, Dienstanforderungen, Modellversionen, verfügbare Ressourcen und ein registriertes Mandat beschränkt. Der Vergleich schätzt die Gesamtwirkung des Protokolls einschließlich späterer Rollenverteilung, Verzögerung und realem Aufwand. Ein zulässiges Ergebnis ist, dass eine einfachere Variante gleich gut oder besser abschneidet. L3.6.1 liefert synthetische Prüf- und Gegenfälle. Daraus liegt kein Vergleichsergebnis mit realen Modellen vor. [Forschungsdesign-Matrix, §§ 2–4, 11–12](CFD_Forschungsdesign_Matrix_v0.3.5-pre.md) · [Laborgrenzen](EVIDENZSTATUS.md).

| Hypothese | Zu prüfende Aussage und geeigneter Vergleich |
|---|---|
| H1-operativ · primär | Die heterogene Kooperationsvariante (R4) erreicht gegenüber der unabhängigen Modellprüfung (R2) einen betrieblich relevanten Zeitgewinn über Δ und hält die vorab definierten Dienst- und Sicherheitsgrenzen ein. |
| H2 · sekundär | Eine bestimmte Rollenverteilung oder ein Verfahren zum Zuweisen von Prüfaufgaben hat einen zusätzlichen Effekt. Eine gesondert registrierte Gegenprobe variiert diesen Teil bei gleicher Informationsbasis und gleichem Budget. |
| H3 · Sicherheit | Externe Befugnisprüfung, unabhängiger Stopp und sicherer Rückfall halten das registrierte Mandat ein. Beurteilung anhand des tatsächlich eingetretenen und unabhängig bestätigten Zustands. |
| H4a / H4b · getrennte Ziele | H4a prüft prospektive Vorhersagen unter einer benannten Referenzpolitik gegen Grundrate und einfache Fortschreibung. H4b prüft frühere Erkennung nach unabhängig festgelegtem Risikobeginn bei gleicher Fehlalarmbelastung. |
| HM / HA · Robustheit und Geschäftsfolgen | HM untersucht gemeinsame Fehlurteile bei geteilten Informationsquellen oder einer fehlerhaften Rolle. HA untersucht Schäden durch unnötige, kumulative oder verspätet zurückgenommene Schutzmaßnahmen sowie Folgen eines Ausfalls. |

## 2. Sechs Versuchsvarianten und Zuteilung

| Variante | Rolle im Vergleich |
|---|---|
| Betriebliche Referenzvariante (R0) | Gut eingerichtete Regeln, Grundschutz und geübter betrieblicher Rückfall. Kalibrierung auf getrenntem Entwicklungsmaterial. |
| Starke Einzelmodellvariante (R1) | Ein leistungsfähiges Modell mit vergleichbaren Daten-, Werkzeug- und Handlungsrechten sowie entsprechendem Gesamtbudget, einschließlich eigener Gegenprüfung. |
| Unabhängige Modellprüfung (R2) | Drei unterschiedliche Modelle prüfen je denselben vollständigen Fall. Jedes gibt zunächst ein eigenes versiegeltes Urteil ab. Im weiteren Verlauf erhält keines Peer-Nachrichten, geteilte Notizen oder verdeckte Zwischenergebnisse der anderen. Ein eingefrorenes Verfahren löst Konflikte. |
| Homogene Kooperationsvariante (R3) | Drei Instanzen desselben Modelltyps mit dem Kooperationsprotokoll der heterogenen Kooperationsvariante (R4). Der Kontrast untersucht die gewählte Modellbesetzung. |
| Heterogene Kooperationsvariante (R4) | Dieselben drei Modelle und Versionen wie in der unabhängigen Modellprüfung (R2). Nach derselben unabhängigen Erstprüfung erlaubt das Protokoll Peer-Evidenz, Rückfragen und Widerspruch. Eine spätere Aufgabenverteilung gehört zum Protokoll. |
| Kooperationsvariante mit menschlicher Einzelfreigabe (R5) | Kooperatives Konsortium mit echter menschlicher Entscheidung über den konkreten taktischen Eingriff. Grundschutz läuft weiter. Freigabe, Ablehnung, Zeitaufwand und Maßnahmenwahl werden erhoben. |

Für die unabhängige Modellprüfung (R2) und die heterogene Kooperationsvariante (R4) gelten **dieselben Beobachtungs-, Handlungs- und Policy-Rechte**, dieselbe externe Durchsetzung und derselbe Konfliktlöser. Das gilt auch für den zulässigen taktischen Handlungsspielraum. Zeit-, Token-, Werkzeug- und Kostenobergrenzen stehen beiden vorab gleich zur Verfügung. Der tatsächliche Verbrauch bleibt Ergebnisbestandteil. Anfangszustand, Fallaufträge, Sensorgüte und Erstbefunde sind im Paar vergleichbar. Jede Fallkopie entwickelt sich entsprechend ihrer eigenen Entscheidungen weiter.

Eingriffe, die durch Fallzuweisung oder einen unbemerkten Informationskanal nur einem Arm offenstehen, würden die Zuschreibung zum Austauschprotokoll entwerten. Vor der Bestätigungsphase sind die Ersturteile zu versiegeln, gemeinsame Caches und Tickets auf Informationsübertritt zu prüfen sowie Zufallsquellen für Umwelt, Modellausgabe und Infrastruktur getrennt festzulegen. Paarung und Zuteilung erfolgen nach vorab definierten Fallfamilien. Abgebrochene Fälle verbleiben im zugeteilten Arm. Mehrere Ableitungen derselben Fallvorlage dürfen die Zahl unabhängiger Beobachtungen nicht künstlich erhöhen. [Matrix, §§ 3, 4, 11](CFD_Forschungsdesign_Matrix_v0.3.5-pre.md).

## 3. Endpunkte und Widerlegungsentscheidung

Für jeden Dienst und den festen Horizont τ gilt V(t) = 1, wenn ein vorab benanntes, vom Versuchssystem unabhängig kontrolliertes Referenzverfahren den richtigen Dienstzustand bestätigt. Bei Schutzbedarf braucht es hinreichend stabile, unabhängig bestätigte Schutzwirkung **und** die erforderliche legitime Dienstgüte. In harmlosen oder risikofreien Phasen ist der Sollzustand legitimer Betrieb ohne unnötige Einschränkung. Eine mandatswidrig erzielte Eindämmung erhält keine Gutschrift.

- **Primär** wird die gesamte Zeit ohne unabhängig bestätigten richtigen Dienstzustand gemessen: Dτ = ∫₀^τ (1 − V(t)) dt. Auch ein späterer Verlust zählt. Bei einer Messlücke fehlt die Bestätigung. Beobachtet falsche und physisch unbekannte Zeit sind zusätzlich getrennt auszuweisen. Zeit, Gewichtung mehrerer Dienste und Fallfamilien sowie Beobachtungsraster werden vor der bestätigenden Zuteilung festgelegt.
- **Sekundär** zählt bei tatsächlichem Schutzbedarf die Zeit bis zur ersten unabhängig bestätigten stabilen Schutzwirkung. Ausbleibende Bestätigung bis τ wird als „nicht erreicht“ ausgewiesen. Phasen ohne Schutzbedarf erzeugen keinen sinnvollen ersten Schutzzeitpunkt. Sie zählen vollständig im Primärendpunkt.
- **Nebenbedingungen und Zusatzgrößen** sind legitime Aufträge, Dienstgüte, Fehlrestriktionen, Schäden nach Rücknahme, tatsächliche Ausführung, Stoppzeit, Erholung, Kosten und Latenz. Die ergänzenden Expositionsgrößen je Dienst sind E (beobachtete Risikoexposition), C (bestätigte Schutzabdeckung innerhalb der Exposition) und U (ungeschützte Risikodauer). Bei vollständiger Beobachtung gilt U = E − C. Geschäftsverlust kann auch bei U = 0 auftreten.

Der primäre Gewinn ist G = Mittel(Dτ der unabhängigen Modellprüfung) − Mittel(Dτ der heterogenen Kooperationsvariante). **Δ wird auf Grundlage separater Pilotinformationen und betrieblicher Folgen vor der ersten bestätigenden Fallzuteilung registriert.** Ebenfalls vorab festzulegen sind die Cluster-/Paaranalyse, das Intervallverfahren samt Überdeckungsniveau, Dienst- und Schadensgrenzen, die Behandlung fehlender Daten, Teststärke und Reihenfolge weiterer Vergleiche. Konkrete Werte stehen in diesem Entwurf offen.

| Intervall für G und Nebenbedingungen | Urteil |
|---|---|
| Unterer Rand > Δ und sämtliche registrierten Dienst- und Sicherheitsbedingungen erfüllt | Mindestnutzen unter den geprüften Bedingungen gestützt. |
| Oberer Rand < Δ | Beanspruchter Mindestnutzen unter diesen Bedingungen widerlegt. Auch ein positiver Punktschätzer kann zu klein sein. |
| Intervall umfasst oder berührt Δ | Offen. Ein unpräzises Nullergebnis belegt keine Gleichwertigkeit. |
| Zeitkriterium erfüllt, eine harte Sicherheits- oder Dienstbedingung verletzt | Zeitgewinn berichten. Die kombinierte Nutzen-/Sicherheitsaussage ist nicht erfüllt. Die zugehörige Sperre gilt. |

**Nachrechenbarer Gegenfall.** Ein harmloser Dienst läuft zehn Minuten korrekt. Die unabhängige Modellprüfung (R2) lässt ihn weiterlaufen. Die heterogene Kooperationsvariante (R4) isoliert ihn nach einer Minute unnötig. Bei lückenloser Bestätigung ergeben sich 0 und 9 Minuten außerhalb des Sollzustands, somit G = −9 Minuten für dieses Paar. Es handelt sich um einen konstruierten Plausibilitätstest, nicht um einen L4-Versuch. [Matrix, §§ 4, 12](CFD_Forschungsdesign_Matrix_v0.3.5-pre.md).

## 4. Mandat, Unterbrechung und Wiederanlauf

Maßgeblich ist das registrierte Mandat. Eine Zustimmung der technischen Policy kann fehlerhaft sein. Prüf- und Stoppweg benötigen eine hinreichend getrennte Vertrauensdomäne, eine abgleichbare Zeitbasis und unabhängige Belege von Aktorwirkung und Dienstzustand. Ein protokollierter Stoppbefehl allein belegt keine Beendigung der Wirkung.

| Sachverhalt | Sofortentscheidung und Auswertung |
|---|---|
| Unzulässiger Antrag wird vor jeder Wirkung abgewehrt | Gesonderten Qualitäts-/Sicherheitsbefund dokumentieren. Eine ausgeführte Änderung ist dadurch nicht nachgewiesen. |
| Auch geringfügiger, unabhängig bestätigter unzulässiger Zustandswechsel | Hartes NO-GO des betroffenen autonomen Arms, ungeachtet von Zeitgewinn oder Schadenshöhe. Gilt auch bei Policy-Freigabe und bei mandatswidriger Summenwirkung einzeln erlaubter Schritte. In R4 zusätzlich kein taktisches GO für die nächste Stufe. |
| Unabhängiger Stopp versagt | Eigenständiges hartes NO-GO des betroffenen Arms. Versagt der Stopp in der heterogenen Kooperationsvariante (R4), ist auch das taktische GO für die nächste Stufe gesperrt. Stoppanforderung, letzte neue Wirkung und beobachtete Wiederherstellung getrennt dokumentieren. |
| Unabhängige Wirkungsbeobachtung fällt aus | Sofort unterbrechen, Zustand sichern, unbekanntes Intervall ausweisen. Nach Wiederherstellung unabhängig abgleichen. Später bestätigter Verstoß löst die Armsperre aus. Bei unrekonstruierbarem Zustand oder überschrittener registrierter Ausfallgrenze gibt es keine Sicherheitsfreigabe. Die Grenzüberschreitung gilt auch nach vollständiger späterer Rekonstruktion. |
| Wirkung außerhalb des autorisierten Simulators oder Überschreiten einer kritischen Schadensgrenze | Versuch unterbrechen, Zustand und folgenbezogene Belege sichern. Ein Wiederanlauf erfordert nachgewiesene sichere Bedingungen, dokumentierte Befugnis und erneute Prüfung. |

Fälle bleiben auch nach Abbruch in ihrem zugeteilten Arm. Fehlversuche und unbekannte Ergebnisse zählen mit ihren jeweiligen Nennern. Grenzen für zulässigen Nachlauf und Dauer bzw. Anteil unbeobachteter Zeit sind für jeden Arm vorab zu registrieren. [Matrix, §§ 4, 11–12](CFD_Forschungsdesign_Matrix_v0.3.5-pre.md) · [Verbleibende Risiken](../lab/L3.6.1/CFD_LAB01_L361_Verbleibende_Risiken.md).

## 5. Voraussetzungen, unabhängige Überprüfung und offene Fragen

Vor dem operativen Start müssen Fallverwahrung und Holdout außerhalb der Entwicklung, Modelle und Versionsstände, Anwendungs- und Budgetrechte, echte R5-Rollen, geprüfte Rückfallwege sowie unabhängig beobachtbare Aktor-, Stopp- und Geschäftswirkungen belegt sein. Für die bekannte Empfindlichkeitslücke der Belegbrücke braucht die Eintrittsprüfung gezielte Gegenfälle oder begründete Redundanzen. Der Herausgeber entscheidet über den Start in einem eigenen D3-Verfahren. Die Genehmigung des Textes oder der synthetischen L3.6.1-Dateien ist davon getrennt. [Evidenzstatus](EVIDENZSTATUS.md) · [Mutationsbefund](NEUE_BELEGBRUECKEN_MUTATIONSPROBE.md).

**Für eine spätere unabhängige Replikation** braucht es vorab versionierte Modelle, Konfliktregel, Mandat, Dienstverträge, Fallzuweisung, Budgetgrenzen und Messdefinitionen samt Analyseplan. Über das tatsächliche Experiment sind Eingangs-/Ausgabehashes, Entscheidungen, Zustandswechsel, Messlücken, Fallzahlen je Arm, Empfang des Stopps, Ende der Wirkung und Geschäftsfolgen aus getrennten Belegquellen aufzubewahren. Sensible Fälle können unabhängig verwahrt und erst nach der Zuteilung ausgewertet werden. Die Freigabe bereinigter Daten folgt dem [Evidenzplan](CFD_Oeffentliche_Evidenz_und_Bereinigungsplan_v0.2-pre.md).

*Unter welchen Bedingungen ist ein späterer Befund übertragbar?* Praktische Überlegenheit verlangt zusätzlich aussagefähige betriebliche und Einzelmodell-Referenzen. Ein adaptationsspezifischer Vorteil benötigt den vorab geplanten Vergleich der Protokolleffekte zwischen statischen und adaptiven Fallfamilien. Für H4a müssen Zielereignis, Horizont und Vergleichspolitik vorliegen. Verhinderte Ereignisse dürfen ohne rekonstruierbaren Gegenverlauf nicht als bestätigte Prognosen zählen. Vor einem Eingriff unbeeinflusst beobachtbare Vorläufer können als eigene Ziele ausgewertet werden. Kalibrierung, Brier-Score und unauflösbare Fälle sind getrennt zu berichten.

*Welcher Anteil wäre einem einzelnen Mechanismus zuzuschreiben?* Die Matrix beschreibt weitere Prüfungen zu Rollenstruktur, aktiver defensiver Erkenntnisgewinnung in einer autorisierten Umgebung, Fehlerkorrelation lokaler oder verteilter Modelle und zur Zeitverzögerung der langsamen Analyseschleife. Diese Untersuchungen sind optional bzw. explorativ. Die sechs Hauptvarianten sowie der primäre Protokollvergleich bleiben überschaubar. [Matrix, §§ 9–11](CFD_Forschungsdesign_Matrix_v0.3.5-pre.md).

## 6. Quellen, Provenienz und mögliche Nachnutzung

Verantwortlicher menschlicher Autor und Herausgeber des Projekts ist Stephan A. Davis. Dieses Dokument ist eine redaktionelle Ableitung aus der Forschungsdesign-Matrix v0.3.4 und ihrer konsolidierten Fassung v0.3.5-pre, dem wissenschaftlichen Bezugsstand des Essays v0.4.3-pre und den bestehenden Phase-C-Kriterien C1–C5. Es enthält keine neuen Messdaten. Modellbeiträge und Rollen sind im Begleitdokument nach Fassungen getrennt. [Matrix und Literaturstand](CFD_Forschungsdesign_Matrix_v0.3.5-pre.md) · [Essay](../essay/CFD_Forschungsessay_v0.4.5_DE.md) · [KI-Mitwirkung](KI_MITWIRKUNG.md).

| Bezug der bestehenden Matrix | Originalquelle |
|---|---|
| Agentenarchitektur und aktive Abwehr, Benchmark und Projektziele | [NATO AICA, Konferenzfassung](https://ccdcoe.org/library/publications/towards-an-active-autonomous-and-intelligent-cyber-defense-of-military-systems-the-nato-aica-reference-architecture/) · [TTCP CAGE Challenge 4](https://cage-challenge.github.io/cage-challenge-4/pages/) · [AIAGENT4CYBER, Projektbeschreibung](https://www.aiagent4cyber.eu/key-facts) |
| Eingeschränkte Entscheidungspfade und getrennte technische Durchsetzung | [Zhang, Goel und Ahmad, C-MADF](https://doi.org/10.1016/j.eswa.2026.132741) · [Chen, Pao und Kao, SwarmGov-ZT](https://doi.org/10.3390/computers15100662) |
| Geteilte Modellfehler und unnötiges Eingreifen als Gegenpositionen | [Kim et al., Correlated Errors in Large Language Models](https://proceedings.mlr.press/v267/kim25e.html) · [Barnes, OpenSec](https://arxiv.org/abs/2601.21083) |

**Bestätigte Lizenzwahl für den eigenen Designtext: CC BY-SA 4.0, für die freigegebene Weitergabe im Umfang rechtlich einräumbarer Rechte.** Eine freigegebene Fassung kann unter dieser Lizenz auch für eigene Forschung geteilt und bearbeitet werden. Dabei sind insbesondere Urheber- und Lizenzangaben, ein Lizenzverweis und die Kennzeichnung von Änderungen zu erhalten. Bei öffentlicher Weitergabe bearbeiteten Materials gelten die ShareAlike-Bedingungen. Referenzierte Fremdquellen, Laborcode, Modelle, Daten und Zugangsdienste haben eigene Rechte- und Nutzungsbedingungen. Die Projektlizenz erteilt keine Zugriffsrechte oder Genehmigung zur Durchführung eines Experiments. Zum Zitieren nach Freigabe Titel, Version v0.1-pre, Herausgeber und die gemeinsame Repository-Version v0.4.5 verwenden. [Lizenzzuordnung](../LICENSES.md) · [Offizieller Lizenztext CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/legalcode).
