---
name: tests-vor-fertig
description: Etwas erst „fertig“ nennen, wenn der Testlauf in derselben Antwort gelaufen ist
type: feedback
---

Vor „fertig“, „behoben“ oder „Tests grün“ läuft `pytest` in derselben Antwort, und die letzte Zeile der Ausgabe
steht dabei.

**Warum:** Am 2026-01-05 hieß es „behoben“, der Test war aber nur geändert, nicht gelaufen; der Fehler war noch da.

**Wie anwenden:** Gilt für jede Erfolgsmeldung, auch für kleine Änderungen. Läuft die Suite zu lange, den betroffenen
Test einzeln laufen lassen und das dazusagen.

(Das ist ein Beispiel für die Form. Löschen, sobald die erste echte Rückmeldung da ist.)
