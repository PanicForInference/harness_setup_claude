# Diese Zeilen gehören in deine ~/.claude/CLAUDE.md

Claude Code bringt ein eigenes Gedächtnis mit („auto memory“, ab Werk an): Es schreibt selbst Notizen und lädt beim
Start den Anfang von `MEMORY.md`. Dieses Paket ersetzt das nicht, es gibt ihm einen festen, versionierten Ort und
Regeln. Der Ort kommt über `autoMemoryDirectory` in `~/.claude/settings.json` (siehe `settings_beispiel.json`); den
Index musst du Claude dann nicht eigens zu lesen geben.

Die Zeilen unten sagen Claude, wie es mit dem Gedächtnis umgeht. Pfade anpassen.

```markdown
## Gedächtnis

Mein Gedächtnis liegt in `~/gedaechtnis/` und ist ein git-Repo. Die Regeln fürs Schreiben und Kürzen stehen in
`~/gedaechtnis/REGELN.md`; lies sie, bevor du dort zum ersten Mal in einer Sitzung schreibst.

- Korrigiere ich dich oder bestätige ich ausdrücklich einen Weg, lege eine Rückmeldungs-Notiz mit dem Grund an und
  trage sie im Index ein.
- Eine Notiz ist ein Stand von damals. Vor dem Benutzen am Code prüfen; bei Widerspruch gilt der Code.
- Bevor du sagst, wir hätten etwas nie besprochen oder etwas sei offen: `python3 ~/harness_setup_claude/suche/suche.py "<wort>"`.
- Nach Änderungen am Gedächtnis committen.
```

Willst du das eingebaute Gedächtnis nicht benutzen (`"autoMemoryEnabled": false`), geht es auch ohne: Dann setze
zusätzlich die Zeile `@~/gedaechtnis/MEMORY.md` in die `CLAUDE.md`. Ein solcher Import lädt die Datei bei jedem Start
ganz in den Kontext.
