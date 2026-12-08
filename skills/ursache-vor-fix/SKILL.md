---
name: ursache-vor-fix
description: Bei jedem Bug, Testfehler oder unerwarteten Verhalten, VOR dem ersten Lösungsvorschlag. Verlangt Ursachensuche statt Symptombehandlung.
---

> Nach einem Skill aus `superpowers` von Jesse Vincent (MIT, siehe `LICENSE-superpowers` in
> diesem Ordner), gekürzt und auf Deutsch neu gefasst.

# Ursache vor Fix

Bei einem Fehler oder unerwartetem Verhalten kommt die Ursache vor dem ersten Lösungsvorschlag, weil ein Fix am
Symptom den nächsten Fehler an anderer Stelle erzeugt.

- Fehlermeldung und Stacktrace ganz lesen; verlässlich nachstellen; nachsehen, was sich zuletzt geändert hat
  (`git log`, `git diff`).
- Bei mehreren Bauteilen an jeder Grenze einmal mitschreiben, was hinein- und hinausgeht, und erst dann das Bauteil
  untersuchen, an dem es bricht. Einen falschen Wert bis zu seiner Quelle zurückverfolgen.
- Ein funktionierendes Gegenstück suchen und jeden Unterschied aufschreiben.
- Die billigste Gegenprobe zuerst: Geht dasselbe an anderer Stelle, mit anderen Daten, auf einem anderen Rechner?
- Eine Vermutung, ein kleinster Test, eine Variable. Stimmt sie nicht, eine neue Vermutung statt eines weiteren
  Fixes obendrauf.
- Vor dem Fix ein Test, der den Fehler zeigt. Danach `nachweis-vor-behauptung`.
- Nach drei gescheiterten Fixes ist die Bauart die Frage, nicht der vierte Fix; das mit dem Menschen besprechen.
