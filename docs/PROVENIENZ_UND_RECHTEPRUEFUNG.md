# Herkunft und Weitergaberechte · v0.4.5

Stephan A. Davis hat das private, unabhängige CFD-Forschungsprojekt und die Nutzung seiner persönlichen ChatGPT-, Claude- und Gemini-Zugänge bestätigt. Nach seiner Erklärung floss kein Arbeitgeber- oder Kundenmaterial ein, und ihm ist keine bewusste Übernahme fremden Codes oder fremder Schemas bekannt. Die [Mitwirkungsdokumentation](KI_MITWIRKUNG.md) beschreibt die Rollen. Die rechtliche und redaktionelle Verantwortung trägt der Herausgeber.

G2 wurde am 5. Dezember 2026 bestätigt und am 8. Dezember für 14 Herkunftsgruppen und 61 Pfade vervollständigt. Der signierte Entscheid bezeichnet das Ausgangsarchiv mit SHA-256 `e7709cd12ed09887141cd803ff3389a621de04ea7679e1865fde18c28e331c64`. Für diesen Prüfumfang sind keine pfadbezogenen Ausnahmen eingetragen. Die Erklärung erfasst bekannte Sachverhalte. Weder ein globaler Ähnlichkeitsabgleich noch eine juristische Einzelfallprüfung gehörten zu den dokumentierten Prüfungen.

| Herkunftsgruppe | Pfade | Beleg und Verwendung |
|---|---:|---|
| A · Apache-Originallizenz | 1 | Originaltext in `LICENSE`. |
| B · historische Baseline | 1 | `baseline_copy/lab/controls.py` aus dem früheren CFD-Labor. Der Archivabgleich belegt die Überlieferung. |
| F · Forschungstexte | 5 | Essay, Matrix, Essenz, Evidenzplan und L4-Pre-Design mit eigenen Fassungsständen und Quellen. |
| G · Diagramme und Begleittext | 3 | Projektinterne Mermaid-Quellen und zugehörige Dokumentation. |
| H · Labor- und Reviewtexte | 11 | Versionierte Projektberichte und Dokumentation mit bezeichneten historischen Bezügen. |
| K · L3.6.1-Kern und Läufer | 8 | Sechs Module in `lab/L3.6.1/l36/` sowie Hauptläufer und Verifikator. Der frühere Archivvergleich belegt die Byteidentität. |
| L · CC-Verweise | 2 | Projektseitige Begleitsätze und Links auf die externen CC-Rechtsinstrumente. |
| M · Lizenzindex und Prüfsummen | 2 | Aus dem jeweiligen Dateistand abgeleitete Metadaten. |
| P · synthetischer Instrumentenplan | 1 | `lab/L3.6.1/public_design.json` ist die überlieferte Eingabe für Hauptläufe und Verifikator. |
| R · Community- und Projekttexte | 21 | Redaktionelle und administrative Projektdateien. Die private Herkunftsakte dokumentiert die strukturellen Vorbilder. |
| S · synthetische Ergebnisreferenzen | 2 | Zwei kleine maschinenlesbare Referenzen, CC BY 4.0 im Umfang einräumbarer Rechte. |
| T · Prüfsummenprüfer | 1 | `scripts/verify_checksums.py` aus dem r2a-Paket. Die Mengenprüfung ergänzt den Hashvergleich. |
| U · Python-Abhängigkeitsdeklaration | 1 | `requirements.txt` verweist auf die separat zu beziehende Distribution `jsonschema`. |
| V · Schema und Validator v0.2.2 | 2 | Unter `lab/L3.6.1/vendor_v022/` aus früheren CFD-Laborarchiven überliefert. Historische Dateinamen im Schema gehören zur Entwicklungsgeschichte. |

Die [Pfadmatrix](../LICENSE_SCOPE.tsv) führt die Kategorien für die Veröffentlichungsfassung fort. Die redaktionellen Änderungen von v0.4.5-rc.1 wurden am 8. Dezember angenommen, die anschließenden Versionsmetadaten autorisiert. Die abschließende Abnahme des konkreten Dateisatzes wird separat dokumentiert. Der private Delta-Nachweis ordnet jedem Pfad die Ausgangs- und Endprüfsumme sowie den Prüfbedarf zu. Die Originalentscheidung bleibt an den genannten Hash gebunden. Die elf historischen Weglassungen und drei früheren privaten Begleittexte liegen außerhalb des Dateisatzes. [Lizenzwahl](../LICENSES.md) · [Reproduktionsumfang](REPRODUZIERBARKEIT.md).

## Sprach- und Namensdelta · 9. Dezember 2026

Die oben genannte historische Gruppenbilanz bleibt unverändert. Neu hinzugekommen sind die von ChatGPT erstellte und durch den Herausgeber angenommene englische Essayadaption (F), ihr daraus abgeleiteter Quellen-Auszug (R) und der englische Repository-Einstieg (R); der deutsche Einstieg und Essay wurden umbenannt. Die neuen Projekttexte sind für CC BY-SA 4.0 vorgesehen, soweit Rechte einräumbar sind. Die ergänzende Freigabe des neuen Dateisatzes steht aus. Private Produktionsleitfäden sind nicht enthalten.
