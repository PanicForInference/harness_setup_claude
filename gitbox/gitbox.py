#!/usr/bin/env python3
"""Commit und Push, ohne dass ein Token in einer Befehlszeile, in der Shell-History oder in .git/config landet.

Wozu: Lässt man einen Agenten pushen, schreibt er das Token sonst gern in die Remote-URL
(https://TOKEN@host/…). Dann steht es in .git/config, in der History und in jedem Log, das den Befehl zeigt.
Hier liest git das Token über GIT_ASKPASS aus einer Datei, die nur du lesen kannst. Im Befehl steht nur ihr Pfad.

  gitbox.py --token-datei ~/.geheim/git_token --nachricht "Gedächtnis: Stand vom Abend"
  gitbox.py --token-datei ~/.geheim/git_token --nachricht "…" --dateien MEMORY.md themen/

Ohne --dateien wird alles Geänderte im Repo aufgenommen (git add -A). Gibt es nichts zu committen, wird nur gepusht.
Das Repo ist der aktuelle Ordner oder --repo. Der Remote muss eine https-Adresse ohne Zugangsdaten sein.
"""
from __future__ import annotations

import argparse
import os
import stat
import subprocess
import sys
import tempfile
from pathlib import Path


def git(repo: Path, *args: str, env: dict | None = None) -> subprocess.CompletedProcess:
    return subprocess.run(["git", "-C", str(repo), *args], capture_output=True, text=True, env=env)


def pruefe_token_datei(datei: Path) -> str | None:
    """None, wenn die Datei taugt; sonst der Grund. Das Token selbst wird hier nicht gelesen."""
    if not datei.is_file():
        return f"{datei} gibt es nicht"
    if os.name == "posix" and datei.stat().st_mode & (stat.S_IRWXG | stat.S_IRWXO):
        return f"{datei} ist für andere lesbar; erst: chmod 600 {datei}"
    return None


def pruefe_remote(adresse: str) -> str | None:
    if not adresse.startswith("https://"):
        return "der Remote ist keine https-Adresse (für ssh braucht es dieses Werkzeug nicht)"
    if "@" in adresse.split("/")[2]:
        return "in der Remote-Adresse stehen Zugangsdaten; nimm sie heraus: git remote set-url origin https://host/pfad.git"
    return None


ASKPASS = (
    "#!/usr/bin/env python3\nimport os, sys\n"
    "frage = sys.argv[1].lower() if len(sys.argv) > 1 else ''\n"
    "if 'username' in frage:\n    print(os.environ['GITBOX_NUTZER'])\n"
    "else:\n    print(open(os.environ['GITBOX_TOKEN_DATEI'], encoding='utf-8').read().strip())\n")


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="Commit und Push mit Token aus einer Datei.")
    p.add_argument("--token-datei", required=True, type=Path)
    p.add_argument("--nachricht", required=True)
    p.add_argument("--repo", type=Path, default=Path.cwd())
    p.add_argument("--dateien", nargs="*", help="nur diese Pfade aufnehmen (Vorgabe: alles Geänderte)")
    p.add_argument("--nutzer", default="x-access-token", help="Nutzername für den Remote (Vorgabe passt für GitHub und GitLab)")
    a = p.parse_args(argv)

    token_datei = a.token_datei.expanduser().resolve()
    if grund := pruefe_token_datei(token_datei):
        print(f"gitbox: {grund}", file=sys.stderr)
        return 2
    remote = git(a.repo, "remote", "get-url", "origin")
    if remote.returncode != 0:
        print("gitbox: kein Remote „origin“ in diesem Repo", file=sys.stderr)
        return 2
    if grund := pruefe_remote(remote.stdout.strip()):
        print(f"gitbox: {grund}", file=sys.stderr)
        return 2

    add = git(a.repo, "add", *(["--", *a.dateien] if a.dateien else ["-A"]))
    if add.returncode != 0:                 # etwa ein Pfad in --dateien, den es nicht gibt
        print(f"gitbox: git add ging nicht, nichts committet, nichts gepusht: {add.stderr.strip()}", file=sys.stderr)
        return 1
    if git(a.repo, "diff", "--cached", "--quiet").returncode != 0:
        c = git(a.repo, "commit", "-m", a.nachricht)
        if c.returncode != 0:
            print(c.stdout + c.stderr, file=sys.stderr)
            return 1
        print(git(a.repo, "log", "--oneline", "-1").stdout.strip())
    else:
        print("gitbox: nichts zu committen, es wird nur gepusht")

    # git fragt über GIT_ASKPASS nach Nutzer und Passwort. Das Hilfsskript bekommt nur den PFAD der Token-Datei.
    with tempfile.TemporaryDirectory() as tmp:
        helfer = Path(tmp) / "askpass.py"
        helfer.write_text(ASKPASS, encoding="utf-8")
        helfer.chmod(0o700)
        env = dict(os.environ, GIT_ASKPASS=str(helfer), GIT_TERMINAL_PROMPT="0",
                   GITBOX_TOKEN_DATEI=str(token_datei), GITBOX_NUTZER=a.nutzer)
        # credential.helper leer: Sonst merkt sich ein eingerichteter Helfer das Token an anderer Stelle.
        push = git(a.repo, "-c", "credential.helper=", "push", "origin", "HEAD", env=env)
    aus = (push.stdout + push.stderr).strip()
    token = token_datei.read_text(encoding="utf-8").strip()
    print(aus.replace(token, "***") if token else aus)      # falls ein Server das Token in einer Fehlermeldung zurückgibt
    return 0 if push.returncode == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
