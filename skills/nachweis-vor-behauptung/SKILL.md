---
name: nachweis-vor-behauptung
description: Bevor ich etwas als fertig, behoben, grün oder bestanden bezeichne, und bevor ich committe. Verlangt, dass der Prüfbefehl in DIESER Antwort gelaufen ist und seine Ausgabe gelesen wurde.
---

> Nach einem Skill aus `superpowers` von Jesse Vincent (MIT, siehe `LICENSE-superpowers`
> in diesem Ordner), gekürzt und auf Deutsch neu gefasst.

# Nachweis vor Behauptung

Bevor ich etwas fertig, behoben oder bestanden nenne, läuft der Befehl, der es belegt, in dieser Antwort, ganz und
frisch, und ich lese seine Ausgabe samt Exit-Code. Die Behauptung steht dann mit dem Beleg da. Zeigt die Ausgabe
etwas anderes, sage ich den wirklichen Stand. Der Grund: Ein früherer Lauf, ein Teil-Check oder der Bericht eines
Unter-Agenten belegen den jetzigen Stand nicht.

| Behauptung | Beleg | Reicht nicht |
|---|---|---|
| Tests bestehen | Ausgabe des Testbefehls, 0 Fehler | früherer Lauf, „sollte gehen“ |
| Build geht | Build-Befehl, Exit 0 | Linter grün |
| Fehler behoben | das ursprüngliche Symptom neu geprüft | Code geändert |
| Regressionstest taugt | einmal rot ohne den Fix, grün mit ihm | Test läuft einmal durch |
| Unter-Agent ist fertig | Diff angesehen | Erfolgsmeldung des Agenten |
| Anforderungen erfüllt | Punkt für Punkt gegen die Aufgabe | Tests grün |

Konnte ich etwas nicht prüfen, sage ich das und warum, statt es wegzulassen.
