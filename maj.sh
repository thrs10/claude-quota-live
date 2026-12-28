#!/usr/bin/env bash
# Met a jour la barre depuis GitHub. Lance par cron (demarrage + chaque nuit).
# Une version cassee n'est jamais adoptee : l'ancienne barre reste en place.
set -uo pipefail
export GIT_TERMINAL_PROMPT=0

DEPOT=$(cd "$(dirname "$0")" && pwd) || exit 1
SOURCE="$DEPOT/claude-status-line.py"
CIBLE="$HOME/.claude/claude-status-line.py"
JOURNAL="$HOME/.claude/claude-status-line-maj.log"
PAUSE=${PAUSE:-30}

note() { echo "$(date '+%F %T') $1" | tee -a "$JOURNAL"; }
echec() { note "ECHEC $1"; exit 1; }

main() {
  mkdir -p "$HOME/.claude" || exit 1
  local ok=0 essai sortie ligne
  for essai in 1 2 3 4 5; do
    if sortie=$(git -C "$DEPOT" pull --ff-only 2>&1); then ok=1; break; fi
    note "ECHEC git pull (essai $essai/5) : $(tail -n 1 <<<"$sortie")"
    if [ "$essai" -lt 5 ]; then sleep "$PAUSE"; fi
  done
  [ "$ok" = 1 ] || echec "mise a jour impossible, barre actuelle gardee"

  if cmp -s "$SOURCE" "$CIBLE"; then
    note "OK deja a jour ($(git -C "$DEPOT" rev-parse --short HEAD))"
  else
    # Essai a blanc avec un faux paquet ; HOME inexistant = aucune trace ecrite.
    ligne=$(echo '{"model":{"display_name":"Test"},"rate_limits":{"five_hour":{"used_percentage":12}}}' \
      | HOME=/nonexistent python3 "$SOURCE" 2>&1) || echec "nouvelle version cassee, barre actuelle gardee"
    [[ $ligne == *Test* && $ligne == *12%* ]] || echec "nouvelle version cassee, barre actuelle gardee"
    if [ -f "$CIBLE" ]; then cp -p "$CIBLE" "$CIBLE.precedent" || echec "sauvegarde"; fi
    cp "$SOURCE" "$CIBLE.nouveau" && mv -f "$CIBLE.nouveau" "$CIBLE" || echec "copie"
    note "OK barre mise a jour ($(git -C "$DEPOT" rev-parse --short HEAD))"
  fi
  # Journal borne a 100 lignes.
  tail -n 100 "$JOURNAL" > "$JOURNAL.tmp" && mv -f "$JOURNAL.tmp" "$JOURNAL"
}
main; exit
