# KI-Co-Worker: Beiträge, Prüfumfang, Anerkennung

**Verantwortlicher menschlicher Autor und Herausgeber:** Stephan A. Davis. Die Verantwortung für wissenschaftliche, redaktionelle, lizenz- und sicherheitsbezogene Entscheidungen liegt beim Menschen.

| System (Projektbezeichnung) | Tatsächlicher Beitrag | Rolle |
| --- | --- | --- |
| ChatGPT GPT-6 Hoch | konzeptionelle Diskussion, Hypothesen, gemeinsame Essay-Ausarbeitung, Quelleneinordnung und Manuskriptrevision | Konzept / Textentwicklung |
| ChatGPT Work GPT-6.1-Sol Max | Architektur- und Forschungs-Audit, R0–R5-Vergleichsdesign, Konstruktion und Härtung des synthetischen Labors, Evidenzsynthese, redaktionelle Konsolidierung, Essay-Fahrplan | Architektur / Code / Redaktion |
| Google Gemini 4 Argon hoch | eigene Konzepte, D1–D6-Schema-/Validatorbeiträge, kritische Gegenproben | Konzept / technische Gegenprüfung |
| Claude Fable 5.2 (Extra hoch) | Zweitgutachten, HM/HA und Zwei-Schleifen-Gegenposition, Gegenprüfskripte zu früheren Laborständen, L4-NO-GO; spätere Mutationsprobe zu L3.6.1 | **getrennte** Gegenprüfung / Testentwicklung; nicht Text-Mitverfasser oder Laborkonstrukteur |
| Claude Opus 5.5 (Extra hoch) | adversariale Prüfung des reduzierten Public-Release-Kandidaten, Hauptlaufreproduktion mit Python 3.11 und 3.13, Wiederholung von Fables Mutationsproben, Lizenzevidenz- und Dokumentationsbefunde | **separate Abschlussgegenprüfung**; nicht blind gegenüber Fable, kein Mitverfasser und kein Laborkonstrukteur |

**Quellenhinweis zum Modus:** Für Claude Fable 5.2 und Claude Opus 5.5 liegt jeweils eine vom Nutzer übermittelte Anzeige der Auswahl **„Extra hoch“** in der Claude-Oberfläche vor. Die Anzeigen sind Beobachtungsbelege für die UI-Einstellung, keine technische Attestierung des ausgeführten Backend-Modells. Die Screenshots bleiben Teil der privaten Forschungsakte.

## Unterschiedliche Empfehlungen werden nicht glattgezogen

Gemini befürwortete den Begriff „redaktionelle Co-Autoren“ zunächst. Work bevorzugte konkrete Tätigkeitszuordnungen. Fable lehnte „Co-Autor“ für sich ab, weil es das Essay nicht mitverfasst hatte; im Abschlussgutachten vom 16.11.2026 bestätigt es die nun gewählte Rollenbezeichnung ausdrücklich. **KI-Co-Worker** ist hier der gemeinsame Oberbegriff, die individuelle Zuordnung der eigentliche Nachweis der Anerkennung.

## Historische Review-Voten und Reichweiten bis zum r2a-Ausgangsstand

- **Gemini v0.3-pre:** Essay JA MIT AUFLAGEN; GitHub kein sofortiges GO. Die Repository-Prüfung ist nicht als vollständige technische Neuabnahme dokumentiert.
- **Work v0.3-pre:** Manuskriptfreigabe wegen Tool-/Dateizugriffsproblemen nicht erteilt; Repository nicht ausreichend prüfbar. Das ist keine neue nachgewiesene wissenschaftliche Widerlegung.
- **Fable v0.3-pre:** Essay JA MIT ÄNDERUNGEN ohne Veto, alle vier früheren Essayblocker ausgeräumt; GitHub technisch bedingtes GO, sofortige Veröffentlichung NEIN. Unabhängige Gegenproben und Reproduktion wurden ausgeführt; neue Mutationsabdeckungslücke dokumentiert.
- **Gemini zu v0.3.2-pre:** Essay JA MIT AUFLAGEN, keine erkennbaren wissenschaftlichen Textblocker; GitHub kein sofortiger öffentlicher Upload. Keine eigenständige neue Vollabnahme der Laborprogramme belegt.
- **Work zu v0.3.2-pre:** Trotz erneut gescheiterter Dateiwerkzeuge konkrete Pecka-Einwände aus einer Quelle vorgetragen (Laufbudget, Matching-Regel); vollständiges Essay/Repo nicht direkt geprüft, daher **nicht ausreichend prüfbar**. Die Hinweise sind in v0.3.3-pre redaktionell verarbeitet.
- **Public Candidate v0.3.3-pre-r1:** anschließend von Work und Claude Opus 5.5 technisch nachgeprüft; diese damalige Teilprüfung bezog sich auf die r1-Bytes.

- **Work zu Public Candidate v0.3.3-pre-r1:** vollständiges Essay und ZIP geöffnet; zwei synthetische Hauptläufe bytegleich reproduziert; methodische und Git-Checkout-Befunde (Lizenz/Provenienz, Fallzählung, U-Unsicherheit und Dokumentation). Essay JA MIT KORREKTUREN; Technik JA MIT AUFLAGEN; Release NEIN.
- **Claude Opus 5.5 zu Public Candidate v0.3.3-pre-r1:** vollständiger Textreview, zwei Hauptläufe auf Python 3.11/3.13 mit identischen Referenzwerten und Wiederholung von Fables Mutationsskripten; A1 unvollständige Lizenzzuordnung; sieben B- und zwei C-Befunde. Essay JA MIT ÄNDERUNGEN; Technik BEDINGTES GO; Release NEIN. Wegen Fables vollständiger Vorgeschichte im selben Chat **keine verblindete, voll unabhängige zweite Stimme**.

Kein Review enthält eine rechtsverbindliche Einwilligung oder Lizenzfreigabe eines Modellanbieters. Die KI-Systeme bildeten **kein operatives CFD-Konsortium** und waren als Reviewer nicht durchgehend blind füreinander. Dies ist **keine kollektiv verantwortete wissenschaftliche Autorenschaft**.


## Wissenschaftliche Delta-Prüfungen und Konsolidierung am 18. und 19. November 2026

| System | Prüfgegenstand und zeitlicher Bezug |
|---|---|
| ChatGPT Work GPT-6.2 Astra Max | Wissenschaftlicher Prior-Art- und Delta-Abgleich am 18. November. Das ursprüngliche Stoppschwellen-Veto und dessen Aufhebung für die Matrix v0.3.1 sind im Work-Gutachten dokumentiert. Die Konsolidierung vom 19. November prüfte separat Originale, Rechte-Gates, Gegenfälle und die synthetische Reproduktion von r2a unter Python 3.12. Die Integrationsfassung v0.4.5-pre-r1, die Matrix v0.3.5-pre und das L4-Pre-Design v0.1-pre erstellte ChatGPT Work GPT-6.2 Astra Max am 19. November nach redaktioneller Vorgabe des Herausgebers. |
| Claude Opus 5.5 · Extra hoch | Wissenschaftliche Delta-Gegenprüfung vom 18. November zu v0.4-pre und v0.3.1. Das Opus-Gutachten bestätigt die Aufhebung des früheren Widerspruchs und begründet den harmlosen Gegenfall sowie die Kontrolle einer fehlerhaften Policy-Freigabe. Die separate Konsolidierung vom 19. November berichtet zwei r2a-Hauptläufe mit Verifikation unter Python 3.11 und 3.13, prüft die elf Weglasskandidaten und benennt die Versions- und Zuschreibungsfragen. Die anschließende Delta-Abnahme vom 19. November erteilte dem Essay v0.4.5-pre-r1 das wissenschaftliche und redaktionelle GO. Opus benannte drei Korrekturen in Repository-Begleitdateien und bestätigte für D2 und D3 das NO-GO. Der redaktionelle L4-Ausblick in v0.4.5-pre-r2 lag dieser Abnahme nicht vor. |
| Google Gemini 4 Argon hoch | Die übernommene Manuskriptdokumentation ordnet Gemini ebenfalls eine Prüfung des früheren wissenschaftlichen Delta-Entwurfs und einen Hinweis zum primären Endpunkt bei harmlosen Fällen zu. Grundlage dieser Zuordnung ist die dokumentierte Vorgängerfassung. |

Die Arbeiten wurden getrennt beauftragt. Insbesondere kannte Opus Teile der Fable-Vorgeschichte und frühere eigene Prüfergebnisse. Arbeitsaufträge, technische Wiederholungen und unabhängige empirische Wirkungsnachweise haben unterschiedliche Reichweiten. Die Modellbezeichnungen benennen die dokumentierten Arbeitssitzungen. Die Freigabeentscheidung liegt bei Stephan A. Davis.

## Sprachtransfer · 9. Dezember 2026

ChatGPT übertrug das deutsche Essay v0.4.5 in American English unter redaktioneller Verantwortung von Stephan A. Davis. Der Herausgeber nahm beide Fassungen nach eigener Lektüre an. Struktur- und Zahlenabgleich sind von einer unabhängigen semantischen oder wissenschaftlichen Gegenprüfung zu unterscheiden.
