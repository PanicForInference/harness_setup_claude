#!/usr/bin/env python3
"""SessionStart-Hook: legt die letzte Übergabe in den Kontext der neuen Sitzung.

Was ein SessionStart-Hook auf stdout schreibt, bekommt Claude als Kontext. Dieses Skript gibt die Datei
UEBERGABE.md aus dem Gedächtnis-Ordner aus, mit einem Rahmen, der sagt, wie alt sie ist und dass sie ein Stand von
damals ist und kein Auftrag. Fehlt die Datei, schreibt es nichts und stört nicht.

Der Ordner kommt aus der Umgebungsvariable GEDAECHTNIS, sonst ~/gedaechtnis.
"""
import os
import sys
import time
from pathlib import Path

ORDNER = Path(os.environ.get("GEDAECHTNIS", Path.home() / "gedaechtnis"))
MAX_ZEICHEN = 6000      # eine Übergabe ist ein Blatt, kein Archiv; was länger ist, wird hier abgeschnitten


def main() -> int:
    datei = ORDNER / "UEBERGABE.md"
    try:
        text = datei.read_text(encoding="utf-8").strip()
        alter_h = (time.time() - datei.stat().st_mtime) / 3600
    except OSError:
        return 0
    if not text:
        return 0
    alter = f"{alter_h:.0f} Stunden" if alter_h < 48 else f"{alter_h / 24:.0f} Tage"
    print(f"=== LETZTE ÜBERGABE (geschrieben vor {alter}) ===")
    print("[Stand von damals, kein Auftrag. Was hier als offen steht, kann inzwischen erledigt sein: am Code und in git nachsehen.]")
    print(text[:MAX_ZEICHEN] + ("\n… (gekürzt)" if len(text) > MAX_ZEICHEN else ""))
    print("=== ENDE ÜBERGABE ===")
    return 0


if __name__ == "__main__":
    sys.exit(main())
