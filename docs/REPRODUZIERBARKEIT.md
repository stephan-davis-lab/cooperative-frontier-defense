# Reproduktion aus dem öffentlichen Quellkandidaten

**Das Labor ist synthetisch; L4 NO-GO.** Dieser öffentliche Kandidat stellt den Quellcode, den synthetischen Versuchsplan und einen zusammenfassenden Referenznachweis bereit. Private historische Archive und große Rohlogs sind ausdrücklich nicht enthalten.

## Anforderungen

Python >= 3.11, `jsonschema` gemäß `lab/L3.6.1/requirements.txt`. In isolierter Umgebung arbeiten; keine produktiven Systeme anbinden. Der Code wurde nicht eigens für fremde Plattformen freigegeben.

## Hauptläufe und Verifikation

Aus dem frisch entpackten Dateibaum arbeiten. Virtuelle Umgebung und Laufergebnisse außerhalb dieser Wurzel anlegen. Der zweite Befehlsteil unten prüft den vollständigen Lieferumfang einschließlich Punktdateien.

```bash
python3 -m pip install -r lab/L3.6.1/requirements.txt
mkdir -p /tmp/cfd-public-review
python3 -B lab/L3.6.1/run_l361.py --out /tmp/cfd-public-review/run_01
python3 -B lab/L3.6.1/run_l361.py --out /tmp/cfd-public-review/run_02
python3 -B lab/L3.6.1/verify_l361.py /tmp/cfd-public-review/run_01 /tmp/cfd-public-review/run_02
python3 -B scripts/verify_checksums.py
```

**Erwartete synthetische Größen je Lauf:** 3.555 konstruierte Fälle (3.279 regulär + 276 Gegenprobenspuren), 4.116 Assertions, 478.471 Ereignisse. Referenz-Hash `events.jsonl`: `8c6c80df3c3fe0f7975b9821f907b0becd30df50250514f56cc99ee0f935f083`. `execution.json` kann sich aufgrund der Laufumgebung unterscheiden. Die beiden tatsächlichen Läufe sind in einem gesonderten Prüfnachweis zu dokumentieren. Die Methode bestätigt intern konsistente Ergebnisse für synthetische Annahmen, **keine reale Schutzwirkung**.

## Vollständige Dateimenge gegen das Manifest prüfen

Das mitgelieferte Prüfsummenskript prüft Inhalte der gelisteten Dateien. Für die Gegenrichtung den folgenden Befehl zusätzlich im frisch entpackten Export ausführen. Ein nicht gelisteter, fehlender oder verlinkter Eintrag sowie ein doppelter Manifestpfad müssen einen Fehlerstatus ergeben. Die Manifestdatei ist von ihrer eigenen Auflistung ausgenommen.

```bash
python3 -B - <<'PY'
from pathlib import Path
import sys

m = Path("checksums/SHA256SUMS.txt")
rows = [line.split("  ", 1)[1] for line in m.read_text().splitlines()
        if line.strip() and not line.lstrip().startswith("#")]
paths = list(Path(".").rglob("*"))
actual = {p.as_posix() for p in paths if p.is_file() or p.is_symlink()}
expected = set(rows) | {m.as_posix()}
extra, missing = sorted(actual - expected), sorted(expected - actual)
links = sorted(p.as_posix() for p in paths if p.is_symlink())
duplicates = len(set(rows)) != len(rows)
print("Zusätzlich", extra, "Fehlend", missing, "Symlinks", links, "Doppelte Einträge", duplicates)
sys.exit(bool(extra or missing or links or duplicates or m.as_posix() in rows))
PY
```

## Was dieser Kandidat ausdrücklich nicht reproduzieren kann

Die alten Tests `replay_original_review.py`, `compare_legacy_measurement.py` und Fables `run_all.sh` benötigen private Referenzarchive und originale Rohspuren. Sie werden **nicht** als öffentlich ausgeführte Prüfungen beworben und sind nicht Teil dieses öffentlichen Kandidaten. Historische Nachweise werden nur als **historische, fremd validierte Privatbefunde** referenziert. Eine selbstständige Prüfung dieser historischen Belegkette ist aus diesem reduzierten Paket nicht möglich; zusätzliche Belege wären erst nach Freigabe bereinigter Ableitungen möglich.

## Ergebnis- und Messgrenzen

Die abgenommenen Prüfregeln haben nach Fables Stummschaltungsprobe keine vollständige Negativfallabdeckung. Gemeinsamer Prozess/Oracle-Domain, fehlende echten Modell- und R5-Human-Versuche und nicht unabhängig erhobene Wirkung schließen eine L4-Freigabe aus. Siehe [Evidenzstatus](EVIDENZSTATUS.md), [Mutationsbefund](NEUE_BELEGBRUECKEN_MUTATIONSPROBE.md).
