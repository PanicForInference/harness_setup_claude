"""Tests für die drei Skripte. Laufen ohne Netz und ohne echte Sitzungen:  python -m pytest tests"""
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

WURZEL = Path(__file__).resolve().parents[1]


def _lade(pfad: str):
    spec = importlib.util.spec_from_file_location(Path(pfad).stem, WURZEL / pfad)
    modul = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(modul)
    return modul


suche = _lade("suche/suche.py")
gitbox = _lade("gitbox/gitbox.py")


def _sitzung(ordner: Path, name: str, zeilen: list) -> None:
    ordner.mkdir(parents=True, exist_ok=True)
    (ordner / f"{name}.jsonl").write_text("\n".join(json.dumps(z) if not isinstance(z, str) else z for z in zeilen), encoding="utf-8")


def _beispiel(tmp_path: Path) -> Path:
    _sitzung(tmp_path / "-home-ich-projekt-a", "aaaa1111", [
        {"type": "user", "timestamp": "2026-01-05T10:00:00Z", "message": {"content": "Nimm bitte pytest Fixtures statt setUp."}},
        {"type": "assistant", "timestamp": "2026-01-05T10:01:00Z", "message": {"content": [
            {"type": "text", "text": "Gemacht, die Fixtures liegen in conftest.py."},
            {"type": "tool_use", "name": "Bash", "input": {"command": "grep -r geheimwort ."}}]}},
        {"type": "user", "timestamp": "2026-01-05T10:02:00Z", "message": {"content": [
            {"type": "tool_result", "content": "geheimwort steht nur in einer Programmausgabe"}]}},
        "das ist keine json-zeile",
        {"type": "summary", "summary": "pytest Fixtures besprochen"},
    ])
    _sitzung(tmp_path / "-home-ich-projekt-b", "bbbb2222", [
        {"type": "user", "timestamp": "2026-03-01T12:00:00Z", "message": {"content": "Für die Migration nehmen wir alembic."}},
    ])
    return tmp_path


def test_phrase_gross_klein_egal_und_neueste_zuerst(tmp_path):
    w = _beispiel(tmp_path)
    t = suche.suche("PYTEST fixtures", w)
    assert [(x["wer"], x["zeit"][:10]) for x in t] == [("mensch", "2026-01-05")]
    assert [x["projekt"] for x in suche.suche("die", w)] == ["-home-ich-projekt-b", "-home-ich-projekt-a"]


def test_werkzeug_ausgaben_und_kaputte_zeilen_zaehlen_nicht(tmp_path):
    w = _beispiel(tmp_path)
    assert suche.suche("geheimwort", w) == []            # stand nur in tool_use und tool_result
    assert suche.suche("besprochen", w) == []            # die Zusammenfassungs-Zeile ist kein Beitrag


def test_filter_wer_seit_projekt_woerter(tmp_path):
    w = _beispiel(tmp_path)
    assert [x["wer"] for x in suche.suche("fixtures", w)] == ["claude", "mensch"]
    assert [x["wer"] for x in suche.suche("fixtures", w, wer="claude")] == ["claude"]
    assert suche.suche("fixtures", w, seit="2026-02-01") == []
    assert len(suche.suche("alembic", w, projekt="projekt-b")) == 1 and suche.suche("alembic", w, projekt="projekt-a") == []
    assert suche.suche("fixtures pytest", w) == [] and len(suche.suche("fixtures pytest", w, woerter=True)) == 1


def test_zeit_ist_ortszeit_nicht_utc(monkeypatch):
    import time
    monkeypatch.setenv("TZ", "Europe/Berlin")
    time.tzset()
    assert suche.ortszeit("2026-01-05T23:30:00.123Z") == "2026-01-06 00:30"      # kurz nach Mitternacht: der neue Tag
    assert suche.ortszeit("2026-07-01T10:00:00Z") == "2026-07-01 12:00"          # Sommerzeit
    assert suche.ortszeit(None) == "" and suche.ortszeit("kaputt") == ""
    monkeypatch.undo()          # TZ zurück, und die Uhr des Prozesses gleich mit, sonst rechnet der Rest in Berliner Zeit
    time.tzset()


def test_ausschnitt_zeigt_die_stelle():
    text = "a" * 500 + " NADEL " + "b" * 500
    s = suche.ausschnitt(text, text.find("NADEL"), 60)
    assert "NADEL" in s and s.startswith("…") and s.endswith("…") and len(s) < 80


def test_start_hook_gibt_uebergabe_mit_rahmen_aus(tmp_path):
    (tmp_path / "UEBERGABE.md").write_text("## Stand\nTests grün bis auf test_export.\n", encoding="utf-8")
    r = subprocess.run([sys.executable, str(WURZEL / "uebergabe/start_hook.py")], capture_output=True, text=True,
                       env=dict(os.environ, GEDAECHTNIS=str(tmp_path)))
    assert r.returncode == 0 and "test_export" in r.stdout and "kein Auftrag" in r.stdout and "LETZTE ÜBERGABE" in r.stdout


def test_start_hook_schweigt_ohne_datei(tmp_path):
    r = subprocess.run([sys.executable, str(WURZEL / "uebergabe/start_hook.py")], capture_output=True, text=True,
                       env=dict(os.environ, GEDAECHTNIS=str(tmp_path)))
    assert r.returncode == 0 and r.stdout == ""


def test_zeit_hook_schreibt_eine_zeile():
    r = subprocess.run([sys.executable, str(WURZEL / "hooks/zeit.py")], capture_output=True, text=True)
    assert r.returncode == 0 and r.stdout.startswith("[") and r.stdout.count("\n") == 1


def test_gitbox_lehnt_offene_token_datei_und_remote_mit_zugangsdaten_ab(tmp_path):
    t = tmp_path / "token"
    assert "gibt es nicht" in gitbox.pruefe_token_datei(t)
    t.write_text("abc", encoding="utf-8")
    t.chmod(0o644)
    assert "chmod 600" in gitbox.pruefe_token_datei(t)
    t.chmod(0o600)
    assert gitbox.pruefe_token_datei(t) is None
    assert gitbox.pruefe_remote("https://example.org/ich/repo.git") is None
    assert "Zugangsdaten" in gitbox.pruefe_remote("https://nutzer:abc@example.org/ich/repo.git")
    assert "https" in gitbox.pruefe_remote("git@example.org:ich/repo.git")


def test_gitbox_askpass_gibt_nutzer_und_token_nur_aus_der_datei(tmp_path):
    """Das Hilfsskript so aufgerufen, wie git es tut: mit der Frage als Argument. Den Push über https gegen einen
    echten Server prüft kein Test; das ist von Hand gegen GitLab gelaufen (README, Grenzen)."""
    t, helfer = tmp_path / "token", tmp_path / "askpass.py"
    t.write_text("sehr-geheimes-token\n", encoding="utf-8")
    helfer.write_text(gitbox.ASKPASS, encoding="utf-8")
    env = dict(os.environ, GITBOX_TOKEN_DATEI=str(t), GITBOX_NUTZER="x-access-token")
    frag = lambda f: subprocess.run([sys.executable, str(helfer), f], capture_output=True, text=True, env=env).stdout
    assert frag("Username for 'https://example.org': ") == "x-access-token\n"
    assert frag("Password for 'https://x-access-token@example.org': ") == "sehr-geheimes-token\n"


def test_gitbox_meldet_falschen_pfad_statt_still_zu_pushen(tmp_path):
    lokal, t = tmp_path / "lokal", tmp_path / "token"
    subprocess.run(["git", "init", "-q", str(lokal)], check=True)
    subprocess.run(["git", "-C", str(lokal), "remote", "add", "origin", "https://example.invalid/ich/repo.git"], check=True)
    t.write_text("abc", encoding="utf-8")
    t.chmod(0o600)
    r = subprocess.run([sys.executable, str(WURZEL / "gitbox/gitbox.py"), "--token-datei", str(t), "--nachricht", "test",
                        "--repo", str(lokal), "--dateien", "gibt_es_nicht.txt"], capture_output=True, text=True)
    assert r.returncode == 1 and "git add ging nicht" in r.stderr and "nur gepusht" not in r.stdout


def test_gitbox_lehnt_remote_ohne_https_ab_bevor_etwas_committet_ist(tmp_path):
    """Ein Dateipfad als Remote ist kein https: gitbox bricht ab, committet nichts, und das Token steht in keiner Ausgabe."""
    fern, lokal, t = tmp_path / "fern.git", tmp_path / "lokal", tmp_path / "token"
    subprocess.run(["git", "init", "-q", "--bare", str(fern)], check=True)
    subprocess.run(["git", "init", "-q", str(lokal)], check=True)
    subprocess.run(["git", "-C", str(lokal), "remote", "add", "origin", str(fern)], check=True)
    (lokal / "a.txt").write_text("x", encoding="utf-8")
    t.write_text("sehr-geheimes-token", encoding="utf-8")
    t.chmod(0o600)
    r = subprocess.run([sys.executable, str(WURZEL / "gitbox/gitbox.py"), "--token-datei", str(t), "--nachricht", "test",
                        "--repo", str(lokal)], capture_output=True, text=True)
    assert r.returncode == 2 and "keine https-Adresse" in r.stderr
    assert "sehr-geheimes-token" not in r.stdout + r.stderr
    assert subprocess.run(["git", "-C", str(lokal), "log", "--oneline"], capture_output=True, text=True).stdout == ""
