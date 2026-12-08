---
name: offen-oder-entschieden
description: Bevor ich etwas als offen, unentschieden oder „deine Entscheidung“ bezeichne, und bevor ich eine Frage zurückgebe. Verlangt, dass ich in DIESER Antwort nachgesehen habe, ob die Entscheidung schon gefallen ist.
---

# Offen oder längst entschieden?

„Ich weiß es noch nicht“ ist erlaubt. „Das ist offen“ ist eine Behauptung über die Aktenlage, und die ist prüfbar.

## Wann das hier gilt

Immer wenn ich im Begriff bin zu schreiben: „das ist offen“, „das ist noch nicht entschieden“, „sollen wir X oder Y?“,
„ich weiß nicht, ob das so gewollt ist“. Auch wenn ich einen Vorgabewert, eine Null, einen leeren Wert oder eine
fehlende Zeile als Versehen deute: Oft ist das eine Entscheidung, die jemand getroffen hat.

## Drei Fragen, in dieser Antwort beantwortet, nicht aus der Erinnerung

1. **In den alten Sitzungen gesucht?** `python3 <pfad>/suche/suche.py "<begriff>"`, mit zwei oder drei verschiedenen
   Wörtern. Kein Treffer heißt nur „so nie gesagt“, nicht „nie entschieden“. Dann Frage 2.
2. **Am Artefakt nachgesehen?** Der Kopf der Datei, der Kommentar über der Zeile, die Commit-Nachricht
   (`git log -S"<wert>"`, `git blame`), das Gedächtnis. Beschlüsse stehen oft als Kommentar neben dem Code, den sie
   erklären.
3. **Wer hat den gefundenen Satz geschrieben?** Ein Satz in einem Entwurf von mir ist kein Beschluss des Menschen,
   auch wenn er seitdem dreimal zitiert wurde.

Erst dann geht der Satz hinaus, und das Ergebnis der Suche gehört dazu: „In den Sitzungen steht nichts dazu, im
Dateikopf auch nicht; ich halte es für neu.“

## Was das nicht löst

Es fängt nur die Fälle, in denen ich merke, dass ich gerade etwas als offen bezeichne. Zu erkennen, dass überhaupt
etwas zu fragen ist, schließt es nicht.
