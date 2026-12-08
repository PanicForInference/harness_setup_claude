---
name: uebergabe
description: Am Ende einer Sitzung oder wenn der Mensch „Übergabe“, „für morgen festhalten“ oder „Schluss für heute“ sagt. Schreibt ein kurzes Blatt, das die nächste Sitzung beim Start im Kontext hat.
---

# Übergabe

Schreibe `~/gedaechtnis/UEBERGABE.md` neu (ganz überschreiben, nicht anhängen), höchstens eine Bildschirmseite:

```markdown
# Übergabe (Datum, Uhrzeit aus `date`, Projekt und Zweig)

## Stand
Was fertig ist und woran man das sieht (Commit, Testlauf). Was angefangen und nicht fertig ist, mit Datei und Stelle.

## Als Nächstes
Ein bis drei Schritte, der erste so genau, dass man ohne Nachlesen anfangen kann.

## Was man wissen muss
Was diese Sitzung gekostet hat herauszufinden und nirgends sonst steht: ein Befehl, der nur so geht; ein Irrweg,
der nicht noch einmal gegangen werden soll; eine Entscheidung des Menschen im Wortlaut.
```

Regeln:
- Nur was aus der Sitzung belegt ist. Was ich vermute, steht als Vermutung da.
- Nichts, was `git log` oder der Code schon sagt.
- Was über diese Aufgabe hinaus gilt (eine Vorliebe, eine Korrektur), gehört nicht hierher, sondern als Notiz ins
  Gedächtnis (`REGELN.md`).
- Danach im Gedächtnis-Repo committen.
