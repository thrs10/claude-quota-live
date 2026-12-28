#!/usr/bin/env bash
# Installe la barre et sa mise a jour automatique. Sans sudo, relancable sans risque.
set -euo pipefail

DEPOT=$(cd "$(dirname "$0")" && pwd)
stop() { echo "ARRET : $1" >&2; exit 1; }

[ "$(uname -s)" = Linux ] || stop "cet installateur est prevu pour Linux"
for outil in git python3 crontab; do
  command -v "$outil" >/dev/null || stop "il manque '$outil' (Debian/Ubuntu : sudo apt install git python3 cron)"
done
case "$DEPOT" in *[!A-Za-z0-9/._-]*) stop "le chemin $DEPOT contient un espace ou un caractere special" ;; esac

echo "1/3 Barre"
bash "$DEPOT/maj.sh" || stop "la barre n'a pas pu etre installee"

echo "2/3 Reglage de Claude Code"
python3 - <<'PY'
import json, os, shlex, shutil, sys, time
f = os.path.expanduser("~/.claude/settings.json")
reglages = {}
if os.path.exists(f):
    try:
        with open(f, encoding="utf-8") as h:
            reglages = json.load(h)
    except ValueError as e:
        sys.exit(f"ARRET : {f} est illisible ({e}), rien n'a ete modifie")
    if not isinstance(reglages, dict):
        sys.exit(f"ARRET : {f} a une forme inattendue, rien n'a ete modifie")
barre = os.path.expanduser("~/.claude/claude-status-line.py")
voulu = {"type": "command", "command": "python3 " + shlex.quote(barre)}
if reglages.get("statusLine") == voulu:
    print("    deja en place")
else:
    if os.path.exists(f):
        copie = f + time.strftime(".bak-%Y%m%d-%H%M%S")
        shutil.copy2(f, copie)
        print("    ancien reglage sauvegarde :", copie)
    reglages["statusLine"] = voulu
    cible = os.path.realpath(f)
    with open(cible + ".nouveau", "w", encoding="utf-8") as h:
        json.dump(reglages, h, indent=2, ensure_ascii=False)
        h.write("\n")
    if os.path.exists(cible):
        shutil.copymode(cible, cible + ".nouveau")
    os.replace(cible + ".nouveau", cible)
    print("    OK")
PY

echo "3/3 Mise a jour automatique (demarrage + chaque nuit a 04:20)"
marque="# claude-quota-live"
# crontab -l sort en erreur quand il n'y a encore aucune tache : c'est normal.
if ! actuel=$(LC_ALL=C crontab -l 2>&1); then
  case "$actuel" in *"no crontab for"*) actuel="" ;; *) stop "crontab illisible : $actuel" ;; esac
fi
{
  if [ -n "$actuel" ]; then grep -vF "$marque" <<<"$actuel" || true; fi
  echo "@reboot /bin/bash $DEPOT/maj.sh >/dev/null 2>&1 $marque"
  echo "20 4 * * * /bin/bash $DEPOT/maj.sh >/dev/null 2>&1 $marque"
} | crontab -
[ "$(crontab -l | grep -cF "$marque")" = 2 ] || stop "les taches cron n'ont pas ete enregistrees"
echo "    OK"
echo
echo "TERMINE. Relance Claude Code : la barre apparait en bas de l'ecran."
