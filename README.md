# claude-quota-live

Une barre en bas de Claude Code qui montre, en direct, où tu travailles, avec quel
modèle, et **combien il te reste de quota** avant d'être bloqué.

![Aperçu de la barre sous Claude Code](docs/apercu.svg)

*Image de démonstration : le projet et les chiffres sont inventés.*

> **Je me suis inspiré de
> [claude-code-limit-tracker](https://github.com/TylerGallenbeck/claude-code-limit-tracker),
> de Tyler Gallenbeck.** J'ai tout réécrit avec Claude Code et je l'ai mis à jour.
>
> Son outil : <https://github.com/TylerGallenbeck/claude-code-limit-tracker>
>
> Voir [Origine du projet](#origine-du-projet).

- **Les vrais chiffres** : ceux que Claude Code envoie lui-même, rien n'est estimé.
- **Rien à régler** : aucune limite n'est écrite dans le script, il suit ton abonnement.
- **Rien ne sort de ta machine** : la barre ne se connecte à aucun service.
- **Se met à jour toute seule** (Linux), et refuse une version cassée.
- **Léger** : un seul fichier Python, sans dépendance.

## Sommaire

- [Installer sur Linux](#installer-sur-linux)
- [Installer sur Mac ou Windows](#installer-sur-mac-ou-windows)
- [Lire la barre](#lire-la-barre)
- [Comment ça marche](#comment-ça-marche)
- [Mises à jour](#mises-à-jour)
- [En cas de souci](#en-cas-de-souci)
- [Désinstaller](#désinstaller)
- [Origine du projet](#origine-du-projet)

---

## Installer sur Linux

Il faut `git`, `python3`, `cron` et Claude Code. Sur Debian ou Ubuntu :

```bash
sudo apt install git python3 cron
```

Ensuite, **avec l'utilisateur qui se sert de Claude** (pas besoin de sudo) :

1. Copie l'adresse du dépôt : bouton vert **Code** en haut de cette page, onglet HTTPS.
2. Lance, en remplaçant `ADRESSE` par ce que tu viens de copier :

```bash
git clone ADRESSE ~/.claude-quota-live && bash ~/.claude-quota-live/installer.sh
```

3. Relance Claude Code : la barre apparaît en bas de l'écran.

L'installateur :

- copie la barre dans `~/.claude/` ;
- ajoute la clé `statusLine` dans `~/.claude/settings.json`, sans toucher à tes autres
  réglages, après en avoir fait une sauvegarde. Si tu avais déjà une barre, elle est
  remplacée ;
- ajoute deux tâches cron pour les mises à jour.

Tu peux le relancer sans risque.

## Installer sur Mac ou Windows

La barre est la même, mais l'installateur est prévu pour Linux. Clone le dépôt, puis
ajoute cette clé dans le fichier `.claude/settings.json` de ton dossier personnel, avec
le vrai chemin du clone.

Mac :

```json
"statusLine": { "type": "command", "command": "python3 /CHEMIN/DU/CLONE/claude-status-line.py" }
```

Windows :

```json
"statusLine": { "type": "command", "command": "python -X utf8 C:/CHEMIN/DU/CLONE/claude-status-line.py" }
```

Sous Windows, `-X utf8` est obligatoire : sans lui, la barre peut rester vide à cause
des emoji. Pour mettre à jour : `git pull` dans le clone.

---

## Lire la barre

Les numéros renvoient à l'image du haut.

| # | Exemple | Ce que ça veut dire |
|---|---|---|
| 1 | `claude-status-line` | Le nom de la barre |
| 2 | `📁 mon-projet` | Le dossier dans lequel Claude travaille |
| 3 | `🌿 main` | La branche git, s'il y en a une |
| 4 | `🤖 Opus 5.5` | Le modèle utilisé en ce moment |
| 5 | `💬 ctx 15%` | Part de la conversation déjà remplie. Près de 100 %, Claude résume et peut oublier des détails |
| 6 | `⚡ 5 h 67% (RAZ 1h58)` | Quota de 5 heures, et temps avant sa remise à zéro |
| 7 | `📅 7 j 91% (RAZ 20h08)` | Quota de la semaine, et temps avant sa remise à zéro |

Si Claude Code envoie un jour d'autres quotas, ils s'affichent tout seuls à la suite.

### Les couleurs

![Code couleur](docs/couleurs.svg)

---

## Comment ça marche

```mermaid
flowchart LR
    A["Claude Code"] -- "modèle, dossier, quotas" --> B["claude-status-line.py"]
    B -- "une ligne en couleurs" --> C["Barre en bas de l'écran"]
```

Claude Code envoie au script un petit paquet d'informations, le script en tire une ligne,
et Claude Code l'affiche.

Le dernier paquet reçu est gardé dans `~/.claude/claude-status-line-payload.json`, pour
pouvoir vérifier les chiffres. Il contient des informations sur ta session (dossier de
travail, par exemple) : **regarde ce qu'il y a dedans avant de le partager**.

Les noms de dossier, de branche et de modèle sont nettoyés avant affichage : un dépôt
piégé ne peut pas glisser de codes cachés dans ton terminal.

### Essayer avec de faux chiffres

```bash
echo '{"model":{"display_name":"Opus 5.5"},"workspace":{"current_dir":"/tmp/mon-projet"},"context_window":{"used_percentage":15},"rate_limits":{"five_hour":{"used_percentage":67},"seven_day":{"used_percentage":91}}}' | python3 ~/.claude/claude-status-line.py
```

Résultat, en couleurs :

```
claude-status-line | 📁 mon-projet | 🤖 Opus 5.5 | 💬 ctx 15% | ⚡ 5 h 67% | 📅 7 j 91%
```

---

## Mises à jour

Sous Linux, elles se font au démarrage de la machine et chaque nuit à 04:20.

- Une nouvelle version est essayée avant d'être adoptée. Si elle est cassée, l'ancienne
  barre reste en place.
- La version d'avant est gardée dans `~/.claude/claude-status-line.py.precedent`.
- Journal : `~/.claude/claude-status-line-maj.log`.

Mettre à jour tout de suite :

```bash
bash ~/.claude-quota-live/maj.sh
```

## En cas de souci

| Ce que tu vois | Quoi faire |
|---|---|
| Pas de barre | Relance Claude Code, puis essaie la commande de test ci-dessus |
| `quota : tape /usage` | Les quotas ne sont pas encore arrivés : début de session, ou abonnement sans quotas |
| Des carrés à la place des emoji | La police du terminal ne connaît pas les emoji : change de police ou de terminal |
| La barre ne se met plus à jour | Regarde la fin de `~/.claude/claude-status-line-maj.log` |

## Désinstaller

1. Lance `crontab -e` et retire les deux lignes qui finissent par `# claude-quota-live`.
2. Retire la clé `statusLine` de `~/.claude/settings.json`.
3. Supprime le dossier `~/.claude-quota-live`.

## Origine du projet

Je me suis inspiré de
[claude-code-limit-tracker](https://github.com/TylerGallenbeck/claude-code-limit-tracker),
de Tyler Gallenbeck : l'idée d'afficher les quotas dans la barre de Claude Code vient de
là. Merci pour le point de départ.

Son outil : <https://github.com/TylerGallenbeck/claude-code-limit-tracker>

J'utilisais cet outil, mais sa dernière mise à jour date de mai 2026 et ses chiffres
n'étaient plus justes chez moi. **J'ai donc tout réécrit avec Claude Code**, l'assistant
de programmation d'Anthropic, et je tiens cette version à jour.

Ce qui a changé :

| | claude-code-limit-tracker | claude-quota-live |
|---|---|---|
| D'où viennent les chiffres | Estimés à partir des fichiers de session | Envoyés par Claude Code |
| Limites de l'abonnement | Dans un fichier à tenir à jour | Aucune à connaître |

Ce n'est pas un fork au sens de GitHub : aucun code de l'original n'est repris.

---

Projet indépendant, sans lien avec Anthropic.
