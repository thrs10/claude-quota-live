#!/usr/bin/env python3
"""claude-status-line — la status line de Claude Code.

Affiche les VRAIS quotas envoyes par Claude Code, et porte son nom en tete de
ligne pour qu'on sache tout de suite ce qu'on regarde.

Claude Code passe un JSON sur stdin. Depuis la 2.1.x il y met `rate_limits`
(fenetre de 5 h et fenetre de 7 jours, cote serveur Anthropic) et
`context_window`. Ce script les lit tels quels : aucune limite n'est ecrite en
dur ici, donc rien ne peut devenir faux quand Anthropic change les paliers.

Remplace claude-code-limit-tracker (abandonne le 18/05/2026), qui estimait
l'usage en relisant les .jsonl locaux et le comparait a un fichier de limites
fige -> il annoncait 196 % d'Opus.
"""
import json
import os
import sys

# Trace du dernier JSON recu, pour pouvoir verifier ce que Claude Code envoie.
NOM = "claude-status-line"
TRACE = os.path.expanduser("~/.claude/claude-status-line-payload.json")
# Pose par ~/scripts/claude-status-line-verif.py quand Claude Code change la forme de
# ce qu'il envoie : la barre le dit au lieu d'afficher un chiffre faux en silence.
DRAPEAU = os.path.expanduser("~/.claude/claude-status-line-a-revoir.txt")

GRIS = "\033[38;5;245m"
VERT = "\033[38;5;77m"
ORANGE = "\033[38;5;214m"
ROUGE = "\033[38;5;203m"
RAZ = "\033[0m"


def propre(texte, maxi=60):
    """Retire les caracteres de controle et borne la longueur.

    Anti-injection de sequences d'echappement dans le terminal : un depot piege
    (nom de branche ou de dossier avec des codes ANSI) ne doit pas pouvoir
    detourner l'affichage de la barre. S'applique aux textes venant d'ailleurs :
    dossier, branche git, nom du modele.
    """
    net = "".join(c for c in str(texte)
                  if ord(c) >= 0x20 and not (0x7f <= ord(c) <= 0x9f))
    return net[:maxi]


def couleur(pct):
    if pct is None:
        return GRIS
    if pct >= 85:
        return ROUGE
    if pct >= 60:
        return ORANGE
    return VERT


def trouver(obj, cle):
    """Premier noeud nomme `cle` n'importe ou dans le JSON (forme non figee)."""
    if isinstance(obj, dict):
        if cle in obj:
            return obj[cle]
        for v in obj.values():
            trouve = trouver(v, cle)
            if trouve is not None:
                return trouve
    elif isinstance(obj, list):
        for v in obj:
            trouve = trouver(v, cle)
            if trouve is not None:
                return trouve
    return None


def chemin(payload, *cles):
    """Lit un chemin EXACT du payload (model.display_name), sans fouiller.

    La recherche large de `trouver()` sert de repli : elle prend la premiere cle
    du bon nom trouvee, donc un champ homonyme ajoute un jour par Claude Code
    pourrait la detourner. Le chemin exact, lui, ne peut pas se tromper de source.
    """
    noeud = payload
    for cle in cles:
        if not isinstance(noeud, dict) or cle not in noeud:
            return None
        noeud = noeud[cle]
    return noeud


def pourcentage(noeud):
    """Lit le % d'utilisation, quel que soit le nom du champ."""
    if not isinstance(noeud, dict):
        return None
    for champ in ("used_percentage", "utilization", "used_pct", "percent_used"):
        val = noeud.get(champ)
        if isinstance(val, (int, float)):
            return float(val) * 100 if val <= 1 and champ == "utilization" else float(val)
    return None


def reste(noeud):
    """Temps restant avant remise a zero, en h/min, depuis resets_at."""
    if not isinstance(noeud, dict):
        return None
    brut = noeud.get("resets_at") or noeud.get("reset_at")
    if brut is None:
        return None
    import datetime as dt

    try:
        if isinstance(brut, (int, float)):
            fin = dt.datetime.fromtimestamp(float(brut), dt.timezone.utc)
        else:
            fin = dt.datetime.fromisoformat(str(brut).replace("Z", "+00:00"))
    except (ValueError, OSError, OverflowError):
        return None
    secondes = (fin - dt.datetime.now(dt.timezone.utc)).total_seconds()
    if secondes <= 0:
        return None
    heures, minutes = int(secondes // 3600), int((secondes % 3600) // 60)
    return f"{heures}h{minutes:02d}" if heures else f"{minutes}min"


ETIQUETTES = {"five_hour": "⚡ 5 h", "seven_day": "📅 7 j"}


def etiquette(cle):
    """Nom lisible d'une fenetre de quota, deduit de sa cle (aucune table a tenir).

    seven_day_opus -> Opus · seven_day_fable -> Fable · une fenetre inconnue
    s'affiche quand meme, sous son nom."""
    if cle in ETIQUETTES:
        return ETIQUETTES[cle]
    nom = cle
    for prefixe in ("seven_day_", "five_hour_"):
        if nom.startswith(prefixe):
            nom = nom[len(prefixe):]
    return nom.replace("_", " ").title()


def bloc(noeud, etiq):
    pct = pourcentage(noeud)
    if pct is None:
        return None
    restant = reste(noeud)
    texte = f"{etiq} {pct:.0f}%"
    if restant:
        texte += f" (RAZ {restant})"
    return f"{couleur(pct)}{texte}{RAZ}"


def branche(dossier):
    """Branche git lue dans .git/HEAD, sans lancer de sous-processus."""
    chemin = dossier
    for _ in range(6):
        tete = os.path.join(chemin, ".git", "HEAD")
        if os.path.isfile(tete):
            try:
                with open(tete, encoding="utf-8") as f:
                    ligne = f.read().strip()
            except OSError:
                return None
            return ligne.rsplit("/", 1)[-1] if ligne.startswith("ref:") else ligne[:7]
        parent = os.path.dirname(chemin)
        if parent == chemin:
            return None
        chemin = parent
    return None


def main():
    try:
        payload = json.load(sys.stdin)
    except (json.JSONDecodeError, ValueError):
        payload = {}

    try:  # trace facultative : jamais bloquante
        with open(TRACE, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=1, ensure_ascii=False)
    except OSError:
        pass

    dossier = (chemin(payload, "workspace", "current_dir")
               or trouver(payload, "current_dir") or os.getcwd())
    morceaux = [f"{GRIS}{NOM}{RAZ}",
                f"{GRIS}📁 {propre(os.path.basename(str(dossier))) or '/'}{RAZ}"]

    nom_branche = branche(str(dossier))
    if nom_branche:
        morceaux.append(f"{GRIS}🌿 {propre(nom_branche)}{RAZ}")

    # Le modele courant, tel que Claude Code l'annonce a chaque rafraichissement :
    # il suit donc /model, le mode rapide et la bascule automatique, sans table
    # de versions a tenir (Opus 5, Opus 5.5, Fable 5.2, Sonnet, Haiku...).
    modele = (chemin(payload, "model", "display_name")
              or chemin(payload, "model", "id")
              or trouver(payload, "display_name"))
    if modele:
        morceaux.append(f"🤖 {propre(modele)}")

    ctx = pourcentage(trouver(payload, "context_window"))
    if ctx is not None:
        morceaux.append(f"{couleur(ctx)}💬 ctx {ctx:.0f}%{RAZ}")

    fenetres = trouver(payload, "rate_limits")
    quotas = []
    if isinstance(fenetres, dict):
        # 5 h puis 7 j d'abord, puis TOUTE autre fenetre que Claude Code enverra
        # un jour (seven_day_opus, seven_day_sonnet, un eventuel seven_day_fable...).
        ordre = [c for c in ("five_hour", "seven_day") if c in fenetres]
        ordre += sorted(c for c in fenetres if c not in ordre)
        for cle in ordre:
            morceau = bloc(fenetres[cle], etiquette(cle))
            if morceau:
                quotas.append(morceau)
    if quotas:
        morceaux.extend(quotas)
    else:
        morceaux.append(f"{GRIS}quota : tape /usage{RAZ}")

    if os.path.exists(DRAPEAU):
        morceaux.append(f"{ROUGE}\u26a0 maj ?{RAZ}")

    print(" | ".join(morceaux))


if __name__ == "__main__":
    main()
