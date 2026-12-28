# claude-quota-live

[🇬🇧 English version](#english-version)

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

---

# English version

[🇫🇷 Version française](#claude-quota-live)

A status line at the bottom of Claude Code that shows, live, where you are working, which
model you are using, and **how much quota you have left** before you get blocked.

![Preview of the status line in Claude Code](docs/apercu.svg)

*Demo picture: the project and the numbers are made up. The bar itself is in French;
every item is explained [below](#reading-the-bar).*

> **I was inspired by
> [claude-code-limit-tracker](https://github.com/TylerGallenbeck/claude-code-limit-tracker)
> by Tyler Gallenbeck.** I rewrote everything with Claude Code and brought it up to date.
>
> The original tool: <https://github.com/TylerGallenbeck/claude-code-limit-tracker>
>
> See [Where this project comes from](#where-this-project-comes-from).

- **Real numbers**: the ones Claude Code sends, nothing is estimated.
- **Nothing to configure**: no limit is written in the script, it follows your plan.
- **Nothing leaves your machine**: the bar does not connect to any service.
- **Updates itself** (Linux), and refuses a broken version.
- **Lightweight**: a single Python file, no dependencies.

## Contents

- [Install on Linux](#install-on-linux)
- [Install on Mac or Windows](#install-on-mac-or-windows)
- [Reading the bar](#reading-the-bar)
- [How it works](#how-it-works)
- [Updates](#updates)
- [Troubleshooting](#troubleshooting)
- [Uninstall](#uninstall)
- [Where this project comes from](#where-this-project-comes-from)

## Install on Linux

You need `git`, `python3`, `cron` and Claude Code. On Debian or Ubuntu:

```bash
sudo apt install git python3 cron
```

Then, **as the user who runs Claude** (no sudo needed):

1. Copy the repository address: green **Code** button at the top of this page, HTTPS tab.
2. Run this, replacing `ADDRESS` with what you just copied:

```bash
git clone ADDRESS ~/.claude-quota-live && bash ~/.claude-quota-live/installer.sh
```

3. Restart Claude Code: the bar appears at the bottom of the screen.

The installer (its messages are in French; `TERMINE` means it is done, `ARRET` means it
stopped and tells you why):

- copies the bar into `~/.claude/`;
- adds the `statusLine` key to `~/.claude/settings.json`, leaving your other settings
  alone, after making a backup. If you already had a status line, it is replaced;
- adds two cron jobs for updates.

You can safely run it again.

## Install on Mac or Windows

The bar is the same, but the installer is made for Linux. Clone the repository, then add
this key to `.claude/settings.json` in your home folder, using the real path of the clone.

Mac:

```json
"statusLine": { "type": "command", "command": "python3 /PATH/TO/CLONE/claude-status-line.py" }
```

Windows:

```json
"statusLine": { "type": "command", "command": "python -X utf8 C:/PATH/TO/CLONE/claude-status-line.py" }
```

On Windows, `-X utf8` is required: without it, the bar may stay empty because of the
emoji. To update: `git pull` in the clone.

## Reading the bar

The numbers refer to the picture above.

| # | Example | Meaning |
|---|---|---|
| 1 | `claude-status-line` | Name of the bar |
| 2 | `📁 mon-projet` | Folder Claude is working in |
| 3 | `🌿 main` | Git branch, if there is one |
| 4 | `🤖 Opus 5.5` | Model in use right now |
| 5 | `💬 ctx 15%` | How full the conversation is. Near 100%, Claude summarizes and may forget details |
| 6 | `⚡ 5 h 67% (RAZ 1h58)` | 5-hour quota used, and time left before it resets (`RAZ` = reset) |
| 7 | `📅 7 j 91% (RAZ 20h08)` | Weekly quota used (`7 j` = 7 days), and time left before it resets |

If Claude Code sends other quotas one day, they show up on their own at the end.

Colors: **green** below 60%, **orange** from 60 to 84%, **red** from 85%.

## How it works

Claude Code sends the script a small packet of information (model, folder, quotas), the
script turns it into one colored line, and Claude Code displays it.

The last packet received is kept in `~/.claude/claude-status-line-payload.json`, so you
can check the numbers. It contains information about your session (your working folder,
for example): **look at what is inside before sharing it**.

Folder, branch and model names are cleaned before display: a malicious repository cannot
slip hidden codes into your terminal.

Try it with made-up numbers:

```bash
echo '{"model":{"display_name":"Opus 5.5"},"workspace":{"current_dir":"/tmp/my-project"},"context_window":{"used_percentage":15},"rate_limits":{"five_hour":{"used_percentage":67},"seven_day":{"used_percentage":91}}}' | python3 ~/.claude/claude-status-line.py
```

## Updates

On Linux, they run when the machine starts and every night at 04:20.

- A new version is tested before it is adopted. If it is broken, the old bar stays.
- The previous version is kept in `~/.claude/claude-status-line.py.precedent`.
- Log: `~/.claude/claude-status-line-maj.log`.

Update right now:

```bash
bash ~/.claude-quota-live/maj.sh
```

## Troubleshooting

| What you see | What to do |
|---|---|
| No bar | Restart Claude Code, then try the test command above |
| `quota : tape /usage` | "Type /usage": the quotas have not arrived yet (session just started, or a plan without quotas) |
| Squares instead of emoji | Your terminal font has no emoji: change the font or the terminal |
| The bar no longer updates | Check the end of `~/.claude/claude-status-line-maj.log` |

## Uninstall

1. Run `crontab -e` and remove the two lines ending with `# claude-quota-live`.
2. Remove the `statusLine` key from `~/.claude/settings.json`.
3. Delete the `~/.claude-quota-live` folder.

## Where this project comes from

I was inspired by
[claude-code-limit-tracker](https://github.com/TylerGallenbeck/claude-code-limit-tracker)
by Tyler Gallenbeck: the idea of showing quotas in the Claude Code status line comes from
there. Thank you for the starting point.

The original tool: <https://github.com/TylerGallenbeck/claude-code-limit-tracker>

I used that tool, but its last update was in May 2026 and its numbers were no longer
accurate for me. **So I rewrote everything with Claude Code**, Anthropic's coding
assistant, and I keep this version up to date.

What changed:

| | claude-code-limit-tracker | claude-quota-live |
|---|---|---|
| Where the numbers come from | Estimated from session files | Sent by Claude Code |
| Plan limits | In a file to keep up to date | None to know |

This is not a fork in the GitHub sense: no code from the original is reused.

---

Independent project, not affiliated with Anthropic.
