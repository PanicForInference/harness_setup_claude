#!/usr/bin/env python3
"""UserPromptSubmit-Hook: schreibt Datum, Uhrzeit und Wochentag in den Kontext.

Ein Sprachmodell hat keine Uhr. Ohne diese Zeile rät es die Zeit aus dem Gespräch, und „gestern“, „vor einer Woche“
oder ein Zeitstempel in einer Notiz stimmen dann nicht. Was ein UserPromptSubmit-Hook auf stdout schreibt, bekommt
Claude zusammen mit deiner Nachricht.
"""
import time

TAGE = ("Montag", "Dienstag", "Mittwoch", "Donnerstag", "Freitag", "Samstag", "Sonntag")
jetzt = time.localtime()
print(f"[{TAGE[jetzt.tm_wday]}, {time.strftime('%Y-%m-%d %H:%M %Z', jetzt)}]")
