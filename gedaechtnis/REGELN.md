# Regeln für dieses Gedächtnis

Das Gedächtnis ist ein Ordner mit Markdown-Dateien in einem git-Repo. Claude liest und schreibt es selbst.
`MEMORY.md` ist der Index und wird jede Sitzung geladen; alles andere wird nur gelesen, wenn der Index dorthin zeigt.

## Was hineinkommt
- **user** (über dich): wer du bist, was du kannst, was du bevorzugst.
- **feedback** (Rückmeldung): was du korrigiert oder ausdrücklich bestätigt hast, mit dem Grund. Der Grund ist das Wichtigste:
  Eine Regel ohne ihren Anlass wird beim nächsten Mal falsch angewandt oder weggekürzt.
- **project** (Projekt): Ziele, Beschlüsse und Randbedingungen, die nicht im Code oder in der git-Geschichte stehen.
- **reference** (Verweis): wo etwas liegt (Adresse, Ticket, Dashboard), nicht dessen Inhalt.

## Was nicht hineinkommt
- Was das Repo schon weiß: Aufbau des Codes, erledigte Fixes, Commit-Geschichte.
- Was nur für diese eine Sitzung gilt. Dafür gibt es `UEBERGABE.md`.
- Zugangsdaten, nie. Nur der Ort, an dem sie liegen.

## Form einer Notiz
Eine Datei, eine Sache. Kopf mit `name`, `description` (ein Satz, an dem man erkennt, wann die Notiz zählt) und `type`
mit einem der vier Werte oben; das ist die Form, die Claude Code selbst für sein Gedächtnis benutzt. Darunter der Inhalt. Bei Rückmeldungen und Projekten zwei
Zeilen dazu: **Warum** und **Wie anwenden**. Daten als Datum, nie als „gestern“ oder „letzte Woche“.

## Pflege
- Vor dem Anlegen nachsehen, ob es die Notiz schon gibt; dann die ändern statt eine zweite zu schreiben.
- Eine Notiz ist ein Stand von damals. Nennt sie eine Datei, eine Funktion oder einen Schalter, wird vor dem Benutzen
  am Code nachgesehen, ob es die noch gibt. Bei Widerspruch gilt der Code.
- Stellt sich eine Notiz als falsch heraus, wird sie berichtigt oder gelöscht, nicht ergänzt.
- Gekürzt wird im Index und in Einzelheiten, nicht beim Warum.
- Nach jeder Änderung committen. Dann ist jedes Kürzen umkehrbar, und `git log -p` zeigt, wann sich was geändert hat.
