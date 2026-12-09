# CFD: Veröffentlichung wissenschaftlich relevanter Belege ohne private Forschungsinhalte

> Historischer, datierter Forschungsstand; Aussagen zu damals offenen Publikationsgates beziehen sich auf diesen Stand. Aktuelle Veröffentlichungsmetadaten: [Freigabe-Gates](RELEASE_GATES.md).

**Stand 19. November 2026 · v0.2-pre · Beleg- und Bereinigungsplan zum privaten Prüfkandidaten v0.4.5-pre-r1**

## Ausgangslage

Der historische Repository-Kandidat v0.3.3-pre-r2a enthält 70 Dateipfade, darunter den aktuellen ausführbaren L3.6.1-Hauptlauf, seine synthetischen Eingaben, technische Prüfdokumentation, Ergebnisreferenzen und Prüfsummen. Die historischen Originalarchive, die großen Rohlogs, Transferchats und private Bibliotheksverweise fehlen bewusst. Das Labor ist im dokumentierten Testumfang ausführbar; der vollständige historische Entwicklungs- und Reviewstrang ist mit dem reduzierten Stand allein nicht vollständig rekonstruierbar.

**Entscheidung:** Private Chats, private Links, persönliche Kennungen, vertrauliche Originalmaterialien und unfreigegebene Fremdinhalte werden nicht veröffentlicht. Forschungsrelevante Nachweise dürfen als überprüfte, datensparsame Ableitungen veröffentlicht werden, wenn Rechte, Aussagekraft und Sicherheitsprüfung für jede einzelne Ableitung vorliegen. Die privaten Originale bleiben unverändert archiviert.

## Kandidaten für eine öffentliche Belegbrücke

| Material | Wissenschaftlicher Zweck | Vorgehen | Freigabe heute |
|---|---|---|---|
| L3.6.1-Quellcode, `public_design.json`, v0.2.2-Schema, benötigte Validatoren | Unabhängiger Hauptlauf und erneute Messung | Herkunft, etwaige Drittanteile und Weitergaberechte **aller tatsächlich enthaltenen Dateien** prüfen; exakte Fassung freigeben | **Nein**, Rechte offen |
| Kleine synthetische Eingaben und Ergebnisreferenzen | Szenarien, Fallmix und erwartete Resultate prüfen | Auf personenbezogene Angaben, eingebettete Pfade und vertrauliche Bezüge prüfen; dokumentierten Versionsstand beilegen | Nur nach Einzelprüfung |
| Neu erzeugte deterministische Hauptlaufergebnisse | Vollständigkeit, Ereignisfolge, Verifikator und Hashes nachrechnen | Mit dem freigegebenen Code aus sauberem Verzeichnis **neu erzeugen**; statt privater Rohlogs nur explizit freigegebene neue Ergebnisse oder ausgewählte Ausschnitte beilegen | Noch offen |
| Historische L0–L3.6.1-Prüfberichte und Manifeste | Entwicklungslinie, Fehlerfunde, Revisionen nachweisen | Relevante Befunde und Testbedingungen als eigenständige, quellverbundene Forschungsnotizen neu fassen; Original-Hash intern sichern, Ableitung neu hashen | Einzelfallentscheidung |
| Adversarielle Gegenproben und Mutationstests | Sichtbarkeit von Messlücken nachvollziehen | Ausführbare Tests oder freigegebene Neubearbeitung veröffentlichen; Rechte an fremd erstellten Skripten vorab klären, mit aktuellem Code neu testen | Noch offen |
| Originalgutachten von KI-Systemen | Historische Auditentscheidungen belegen | Recht und Vertraulichkeit prüfen; vorrangig datensparsame, belegbare Findings mit Version, Prüferrolle und Reproduktion veröffentlichen | Originale **nicht** automatisch |
| Private Chats und ChatGPT-Bibliothekslinks | Für öffentliche Reproduktion nicht zwingend | Nicht übertragen; keine eigenen privaten IDs, Deep Links oder rekonstruierte Dialoge im Git-Verlauf | **Ausgeschlossen** |
| Vollständige historische ZIPs / Transferarchive | Umfassender historischer Replay | In privater Akte belassen; nur freigegebene, neu gepackte und überprüfte Extrakte verwenden | **Ausgeschlossen**, bis gesondert entschieden |

## *Welche Belegteile haben Vorrang?*

**Priorität 1: Aktuelle Wiederholbarkeit.** Ein fremdes Team soll mit dokumentierter Python-Version, Abhängigkeiten, Prüfsummen, synthetischem Versuchsplan, zwei Hauptläufen und Verifikator selbst zu den veröffentlichten Referenzwerten gelangen. Dazu gehört ein vollständiges Dateimanifest, das **auch zusätzliche Dateien erkennt**. Zur technischen Wiederholbarkeit ist das große historische Release-Asset nach den bisherigen Prüfungen nicht erforderlich.

**Priorität 2: Nachweis der wesentlichen Erkenntnisse.** Für den Geschäftsfall mit technisch reduzierter Risikozeit und gleichzeitigem Verlust eines essenziellen Auftrags werden Fallbeschreibung, erwartete Dienstzustände, Prüfkriterien, Eingabekonfiguration und reproduzierbarer Test nach Möglichkeit gemeinsam veröffentlicht. Der Mutationsbefund der Belegbrücke (64 untersuchte Stellen, 16 mit beobachtbarer Einzelwirkung, 48 ohne beobachtbare Einzelwirkung, 47 davon gemeinsam stummschaltbar) braucht einen klar als Testempfindlichkeit ausgewiesenen Nachweis; daraus folgt keine allgemeine Schutzquote.

**Priorität 3: Historische Nachvollziehbarkeit.** Nur jene früheren Befunde und Revisionen, die wissenschaftliche Aussagen im Essay tragen, benötigen eine öffentliche Belegbrücke. Eine datensparsame, eigenständig überprüfbare Neufassung kann dafür geeigneter sein als das ursprüngliche Chat- oder Reviewarchiv.

## Bereinigungs- und Reproduktionsverfahren

1. **Private Originale einfrieren.** Unveränderte historische Datei, ursprüngliche Prüfsumme und Fundstelle nur in der privaten Forschungsakte dokumentieren.
2. **Belegbedarf definieren.** Genau festhalten, welche wissenschaftliche Aussage ein später öffentliches Artefakt nachprüfbar machen soll. Nicht benötigte Materialien bleiben zurück.
3. **Rechte und Drittanteile prüfen.** Auch KI-generierter Code, übernommene Skripte, Schemas, eingebettete Beispiele und Lizenztexte brauchen passende rechtliche Zuordnung. Eine vollständige Lizenzmatrix allein ist keine Rechtefreigabe.
4. **Bereinigte Ableitung herstellen.** Private Kennungen, persönliche Links, Chats und systemfremde Inhalte entfernen. Verändert eine Bereinigung Testdaten oder Funktionscode, die Auswirkungen offenlegen und den Test auf dieser Fassung **neu** ausführen; keine Bytegleichheit zum Original behaupten.
5. **Belegmanifest erstellen.** Für jede öffentliche Ableitung: Kennung, ursprünglicher Forschungsstand, Ableitungsverfahren, entfernte Inhaltsklassen, eigener SHA-256, betroffene Aussagen, Reproduktionsbefehle, erwartete Ergebnisse, bekannte Grenzen und Freigabeentscheidung. Private Originalpfade und Kennungen nicht in das öffentliche Manifest schreiben.
6. **Datenschutz- und Sicherheitstest des tatsächlichen Exports.** Rekursiv alle Dateien und Container inspizieren, zusätzlich zu Regex-Scans manuell prüfen. Git-Historie, eingebettete Dateien, Bilder, Metadaten und eventuell hinzugekommene Dateien einschließen. Keine Freigabe allein aufgrund eines Null-Treffers.
7. **Fremdreproduktion.** Ein Reviewer arbeitet ausschließlich mit dem freigegebenen Bestand. Exitcodes, Softwareumgebung, Dateihashes, unabhängige Nachzählungen und beobachtete Abweichungen werden protokolliert.
8. **Menschliche Release-Entscheidung.** Vertraulichen Security-Meldeweg aktivieren und testen, Lizenz-/Rechtefreigabe belegen, öffentliche Dateiliste und Tag einfrieren, Entscheidung des Herausgebers festhalten.

## Offene Entscheidungen für die nächste Releasevorbereitung

- *Welche historischen Erkenntnisse benötigen **Quellcode und ausführbaren Gegenfall**, welche lassen sich durch einen sauberen technischen Prüfbericht mit Referenz-Hashes belegen?*
- *Sind die benötigten Bestandteile unter `baseline_copy/`, `vendor_v022/`, `l36/`, den Läuferskripten und den Datendateien tatsächlich zur Weitergabe unter den gewählten Lizenzen freigegeben?*
- Für den vorliegenden Prüfexport wurden elf für Hauptläufe und Verifikator entbehrliche Baseline-Dateien weggelassen. Der Herausgeber entscheidet abschließend über diesen Lieferumfang. Die verbleibenden Dateien und ihre Abhängigkeiten sind einzeln zu prüfen.
- *Wie gestalten wir einen separaten `evidence/`-Bereich, der öffentliche Belege sammelt, aber niemals private Originale oder persönliche Kennungen einschließt?*

**Freigabestatus:** Die hier beschriebenen Maßnahmen sind ein Plan, keine bereits ausgeführte Bereinigung der historischen Archive und keine rechtliche Freigabe. Die gemeinsame Kandidatenfassung enthält das Essay v0.4.5-pre-r1 und den [L4-Forschungsentwurf](CFD-L4_Experimental_Research_Design_v0.1-pre.md). Der L3.6.1-Ausführungspfad stammt aus r2a. Rechte und Freigabe der neuen und übernommenen Texte sind gesondert zu dokumentieren. L4 bleibt NO-GO.
