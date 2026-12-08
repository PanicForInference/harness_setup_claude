# harness_setup_claude: Claude Code mit Gedächtnis

Ein kleiner Satz Vorlagen und Skripte, damit Claude Code über Sitzungen hinweg weiß, was besprochen und beschlossen
wurde. Alles ist Klartext und Python ohne Abhängigkeiten. Ins Netz geht nur `gitbox.py`, und nur zu dem git-Remote, den du
selbst einträgst; alles andere liest und schreibt lokal.

Das Paket ist aus einem größeren, über Monate gewachsenen Aufbau herausgezogen und für den Einstieg neu geschrieben.
Es enthält keine Inhalte von dort, nur die Bauweise.

## Das Problem

Eine Sitzung beginnt leer. Was Claude „weiß“, ist das, was beim Start in seinen Kontext geladen wird, und sonst
nichts. Die eingebaute Zusammenfassung langer Sitzungen verliert Wortlaut und Gründe. Darum strauchelt es bei Dingen,
die vor einer Woche besprochen wurden.

## Was Claude Code schon mitbringt

Claude Code hat ein eingebautes Gedächtnis („auto memory“). Laut Dokumentation ist es ab Werk an: Claude schreibt
selbst Notizen nach `~/.claude/projects/<projekt>/memory/` und lädt beim Start die ersten 200 Zeilen oder 25 KB der
dortigen `MEMORY.md`. Mit `/memory` siehst du, ob es bei dir an ist und was drinsteht.

Dieses Paket baut darauf auf, statt ein zweites Gedächtnis daneben zu stellen. Es ergänzt, was ab Werk fehlt:
- einen festen Ort in git statt eines Ordners je Projekt (`autoMemoryDirectory`), damit Kürzen umkehrbar ist;
- Regeln, was eine Notiz taugt (der Grund gehört dazu, der Index sagt wann);
- eine Übergabe für den Stand der laufenden Arbeit;
- die Suche im Wortlaut, wenn keine Notiz etwas sagt;
- Prüf-Skills gegen die drei Fehler, die ein Gedächtnis allein nicht fängt.

## Die Bauweise: drei Schichten

| Schicht | Was | Wann im Kontext | Wozu |
|---|---|---|---|
| Index | `gedaechtnis/MEMORY.md`, eine Zeile je Notiz | jede Sitzung, immer (die ersten 200 Zeilen) | Claude weiß, was es gibt und wann es nachlesen soll |
| Notizen | `gedaechtnis/themen/*.md`, eine Sache je Datei | nur wenn der Index dorthin zeigt | das Dauerhafte: Vorlieben, Korrekturen mit Grund, Beschlüsse |
| Übergabe | `gedaechtnis/UEBERGABE.md`, ein Blatt | beim Start, vom Hook | wo die Arbeit gestern stand |

Darunter liegt, was schon da ist: die Sitzungsdateien von Claude Code. `suche/suche.py` findet darin den Wortlaut,
wenn weder Index noch Notiz etwas sagen.

Die Teilung hat einen Grund. Kontext ist knapp, und alles, was immer geladen wird, verdrängt die Aufgabe. Also ist
immer geladen nur, was klein ist (Index, Übergabe); das Große liegt daneben und wird gezielt geholt.

## Wie die Teile zusammenhängen

```
Sitzungsstart ──► Hook start_hook.py ──► UEBERGABE.md im Kontext
              └─► Claude Code lädt MEMORY.md ──► Index ──► einzelne Notiz bei Bedarf

jede Nachricht ──► Hook zeit.py ──► Datum und Uhrzeit im Kontext

während der Arbeit:
  du korrigierst etwas ──► Claude legt eine Notiz an (REGELN.md) ──► Zeile im Index ──► commit
  „haben wir das nicht besprochen?“ ──► suche.py im Wortlaut der alten Sitzungen
  „fertig“ / „das ist offen“ / ein Bug ──► die drei Prüf-Skills greifen

Sitzungsende ──► Skill uebergabe ──► UEBERGABE.md neu ──► commit (gitbox.py, wenn ein Remote da ist)
```

## Was im Paket liegt

- `gedaechtnis/` — das leere Gerüst: Index, Regeln, zwei Beispielnotizen, die Übergabe, und der Absatz für deine
  `CLAUDE.md`.
- `uebergabe/start_hook.py` — legt die Übergabe beim Start in den Kontext, mit Alter und dem Hinweis, dass sie ein
  Stand von damals ist.
- `hooks/zeit.py` — eine Zeile mit Wochentag, Datum, Uhrzeit bei jeder Nachricht.
- `suche/suche.py` — Wortlaut-Suche in den alten Sitzungen. `--wer mensch` zeigt nur, was du selbst gesagt hast;
  das trennt „beschlossen“ von „Claude hat es vorgeschlagen“.
- `skills/` — vier Skills: `uebergabe`, `nachweis-vor-behauptung`, `offen-oder-entschieden`, `ursache-vor-fix`.
- `gitbox/gitbox.py` — Commit und Push, bei denen das Token aus einer Datei kommt und nie in einem Befehl steht.
- `settings_beispiel.json` — die zwei Hooks als Eintrag für `~/.claude/settings.json`.
- `tests/` — `python -m pytest tests`.

## Einrichten, in dieser Reihenfolge

Jeder Schritt bringt für sich etwas. Nach Schritt 2 ist das Vergessen schon deutlich kleiner.

1. **Gedächtnis anlegen.** `cp -r gedaechtnis ~/gedaechtnis && cd ~/gedaechtnis && git init && git add -A && git commit -m "Gerüst"`.
   `themen/nutzer.md` in ein paar Zeilen ausfüllen.
2. **Claude davon erzählen.** In `~/.claude/settings.json` die Zeile `"autoMemoryDirectory": "~/gedaechtnis"` setzen
   und den Absatz aus `gedaechtnis/CLAUDE_md_schnipsel.md` in `~/.claude/CLAUDE.md`, Pfade anpassen. Neue Sitzung
   starten und mit `/memory` nachsehen, ob der Ordner stimmt. Stand in deinem alten Gedächtnis schon etwas, hole es
   von Hand herüber. Ab jetzt liest und pflegt Claude das Gedächtnis an einem Ort.
3. **Übergabe.** `cp -r skills/uebergabe ~/.claude/skills/` und den SessionStart-Hook aus `settings_beispiel.json` in
   `~/.claude/settings.json` übernehmen (in eine vorhandene Datei einfügen, nicht ersetzen). Am Ende einer Sitzung
   „Übergabe“ sagen.
4. **Uhr.** Den UserPromptSubmit-Hook `zeit.py` ebenso eintragen.
5. **Suche.** `python3 suche/suche.py "ein wort"` einmal von Hand ausprobieren. Der Absatz in der `CLAUDE.md` sagt
   Claude, wann es sie benutzt.
6. **Prüf-Skills.** Die drei übrigen Ordner aus `skills/` nach `~/.claude/skills/` kopieren.
7. **Gedächtnis sichern.** Ein privates Repo anlegen, ein Token nur für dieses Repo in eine Datei mit `chmod 600`,
   dann `gitbox.py`. Erst danach lohnt es sich, Claude selbst pushen zu lassen.

Danach erst Hooks für eigene Ärgernisse und MCP-Server für Dienste, die du wirklich täglich brauchst. Ein MCP-Server
verbindet Claude mit etwas; er macht das Gedächtnis nicht besser, und jeder kostet Kontext.

## Was sich bewährt hat

- **Der Grund gehört zur Regel.** „Tests vor fertig“ hält nicht; „Tests vor fertig, weil am 5.1. ein ungeprüftes
  ‚behoben‘ falsch war“ hält.
- **Der Index sagt wann, nicht was.** „lesen, bevor du etwas als erledigt meldest“ wird befolgt; ein bloßer Titel
  nicht.
- **Notizen sind Stände von damals.** Vor dem Benutzen am Code prüfen. Ein Gedächtnis, dem blind geglaubt wird, ist
  schlimmer als keines.
- **Wortlaut schlägt Zusammenfassung.** Bei „das hatten wir entschieden“ erst suchen, dann behaupten.
- **Git darunter.** Claude kürzt und schreibt um. Mit git ist das umkehrbar, und man traut sich, es machen zu lassen.
- **Klein anfangen.** Zehn gute Notizen wirken mehr als hundert; ein Index, der nicht mehr auf einen Bildschirm
  passt, wird überlesen.

## Grenzen

- `autoMemoryDirectory` und die Grenze von 200 Zeilen stehen so in der Dokumentation von Claude Code (Seite „memory“,
  gelesen im Dezember 2026). Ob ein fester Ordner dann wirklich für alle Projekte gilt, ist hier nicht ausprobiert;
  `/memory` zeigt es.
- Zeiten zeigt und filtert `suche.py` in der Ortszeit des Rechners, auf dem es läuft.
- `suche.py` sucht Wortlaut, keine Bedeutung. „Datenbankumzug“ findet „Migration“ nicht. Das ist Absicht: Ein Treffer
  ist ein Beleg, kein Raten. Mit zwei, drei Wörtern probieren.
- `--wer mensch` zeigt auch, was Hooks und das System in deinem Namen in die Sitzung gelegt haben; ein Treffer dort ist
  nicht immer ein Satz von dir.
- Das Format der Sitzungsdateien ist nicht zugesichert und kann sich mit einer neuen Version von Claude Code ändern;
  dann muss `beitraege()` in `suche.py` angepasst werden.
- `gitbox.py`: Der Push über https ist von Hand gegen einen GitLab-Server gelaufen; ein Test dafür liegt nicht bei
  (die Tests prüfen das Hilfsskript und die Ablehnungen). Gegen GitHub sollte es mit einem fein eingestellten Token
  genauso gehen, geprüft ist das nicht.
- Hooks laufen mit deinen Rechten bei jeder Sitzung. Lies jeden Hook, bevor du ihn einträgst, auch diese.
- Die Tests liefen mit Python 3.11.15 und 3.14.6 auf macOS. Linux und Windows sind nicht geprüft; `zeit.py` und der
  Zeit-Test brauchen eine Zeitzonen-Datenbank, die Windows so nicht hat.

## Herkunft und Lizenz

Zwei Skills (`nachweis-vor-behauptung`, `ursache-vor-fix`) gehen auf `superpowers` von Jesse Vincent zurück (MIT);
dessen Lizenz liegt in den beiden Ordnern. Der Rest steht unter der MIT-Lizenz, siehe `LICENSE`.
