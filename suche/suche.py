#!/usr/bin/env python3
"""Wortlaut-Suche in den eigenen alten Claude-Code-Sitzungen.

Claude Code legt jede Sitzung als JSONL-Datei unter ~/.claude/projects/<projekt>/<sitzung>.jsonl ab.
Dieses Skript sucht darin nach einer Phrase und zeigt, wer sie wann gesagt hat, mit etwas Umgebung.
Es liest nur, braucht nichts außer Python 3.9+ und schickt nichts ins Netz.

  suche.py "pytest fixtures"            exakte Phrase, Groß/klein egal
  suche.py "fixtures" --wer mensch      nur, was du selbst geschrieben hast
  suche.py "alembic" --seit 2026-01-01  nur neuere Sitzungen
  suche.py "retry" --projekt meinrepo   nur Projekte, deren Ordnername das enthält
  suche.py "a b c" --woerter            alle Wörter im selben Beitrag, Reihenfolge egal

Kein Treffer heißt: so wurde es nicht gesagt. Dann erst die Anfrage verdächtigen (anderes Wort, kürzere Phrase),
bevor man schließt, dass es das Gespräch nie gab.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import datetime
from pathlib import Path

WURZEL = Path(os.environ.get("CLAUDE_PROJEKTE", Path.home() / ".claude" / "projects"))


def _text(inhalt) -> str:
    """Der lesbare Text eines Beitrags. Werkzeugaufrufe und ihre Ergebnisse bleiben draußen: Dort stehen Dateiinhalte
    und Programmausgaben, und die würden jede Suche mit Treffern fluten, die niemand gesagt hat."""
    if isinstance(inhalt, str):
        return inhalt
    if isinstance(inhalt, list):
        return "\n".join(t.get("text", "") for t in inhalt if isinstance(t, dict) and t.get("type") == "text")
    return ""


def ortszeit(stempel) -> str:
    """Der Zeitstempel der Sitzungsdatei (UTC, endet auf Z) als Ortszeit „JJJJ-MM-TT HH:MM“. So steht ein Gespräch von
    kurz nach Mitternacht am richtigen Tag, und --seit meint deinen Kalendertag. Unlesbares wird zu ""."""
    try:
        return datetime.fromisoformat(str(stempel).replace("Z", "+00:00")).astimezone().strftime("%Y-%m-%d %H:%M")
    except ValueError:
        return ""


def beitraege(datei: Path):
    """(zeit, wer, text) je Beitrag einer Sitzungsdatei. Kaputte Zeilen werden übersprungen, nicht geraten."""
    try:
        zeilen = datei.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return
    for zeile in zeilen:
        try:
            d = json.loads(zeile)
        except json.JSONDecodeError:
            continue
        if not isinstance(d, dict) or d.get("type") not in ("user", "assistant"):
            continue
        nachricht = d.get("message")
        if not isinstance(nachricht, dict):
            continue
        text = _text(nachricht.get("content")).strip()
        if text:
            yield ortszeit(d.get("timestamp")), "mensch" if d["type"] == "user" else "claude", text


def passt(text: str, frage: str, woerter: bool) -> int:
    """Stelle des Treffers im Text, sonst -1."""
    klein = text.lower()
    if not woerter:
        return klein.find(frage)
    teile = frage.split()
    return klein.find(teile[0]) if teile and all(t in klein for t in teile) else -1


def suche(frage: str, wurzel: Path = WURZEL, *, wer: str | None = None, seit: str | None = None,
          projekt: str | None = None, woerter: bool = False):
    """Treffer als Dicts, neueste zuerst."""
    frage = frage.lower().strip()
    treffer = []
    for datei in sorted(wurzel.glob("*/*.jsonl")):
        if projekt and projekt.lower() not in datei.parent.name.lower():
            continue
        for zeit, sprecher, text in beitraege(datei):
            if (wer and sprecher != wer) or (seit and zeit[:10] < seit):
                continue
            stelle = passt(text, frage, woerter)
            if stelle >= 0:
                treffer.append({"zeit": zeit, "wer": sprecher, "projekt": datei.parent.name, "sitzung": datei.stem,
                                "stelle": stelle, "text": text})
    treffer.sort(key=lambda t: t["zeit"], reverse=True)
    return treffer


def ausschnitt(text: str, stelle: int, breite: int) -> str:
    a, b = max(0, stelle - breite // 2), min(len(text), stelle + breite // 2)
    return ("…" if a else "") + " ".join(text[a:b].split()) + ("…" if b < len(text) else "")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Wortlaut-Suche in alten Claude-Code-Sitzungen.")
    p.add_argument("frage")
    p.add_argument("--wer", choices=("mensch", "claude"))
    p.add_argument("--seit", metavar="JJJJ-MM-TT")
    p.add_argument("--projekt", metavar="TEIL")
    p.add_argument("--woerter", action="store_true", help="alle Wörter im selben Beitrag statt exakter Phrase")
    p.add_argument("-n", type=int, default=10, help="höchstens so viele Treffer zeigen (Vorgabe 10)")
    p.add_argument("-k", type=int, default=300, help="Zeichen Umgebung je Treffer (Vorgabe 300)")
    a = p.parse_args(argv)
    if not WURZEL.is_dir():
        print(f"Kein Ordner {WURZEL}. Liegen die Sitzungen woanders, setze CLAUDE_PROJEKTE.", file=sys.stderr)
        return 2
    treffer = suche(a.frage, wer=a.wer, seit=a.seit, projekt=a.projekt, woerter=a.woerter)
    if not treffer:
        print("KEIN Treffer. So wurde es nicht gesagt; versuch ein anderes Wort oder --woerter.")
        return 1
    for t in treffer[: a.n]:
        print(f"\n── {t['zeit']} · {t['wer']} · {t['projekt']} · {t['sitzung'][:8]}")
        print(ausschnitt(t["text"], t["stelle"], a.k))
    print(f"\n{len(treffer)} Treffer" + (f", gezeigt die neuesten {a.n}." if len(treffer) > a.n else "."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
