# La garde gratuite pour Claude Code — guide en français, pas à pas

**Ce que c'est, en mots simples.** Claude Code est un assistant d'Anthropic qui travaille directement dans les fichiers
de votre projet. Cette garde est un petit programme qui regarde chaque action de Claude Code **avant** qu'elle parte,
et refuse les plus dangereuses : lire un fichier de mots de passe, envoyer quelque chose vers un site inconnu, effacer
tout un projet. Elle est gratuite (licence MIT), son programme se lit en clair, et elle ne parle à aucun serveur.

**Ce qu'elle n'est pas.** Elle **réduit** le risque, elle ne le supprime pas : elle lit le texte de chaque action, et
une action fabriquée au dernier moment, ou passée par un détour, peut lui échapper. Gardez les permissions de Claude
Code, vos sauvegardes et votre relecture. Ses limites précises sont listées dans le README (« Known limits »).

## Ce qu'il vous faut
- **Claude Code**, la version qui s'utilise dans une fenêtre de commande. Il demande un **abonnement payant** chez
  Anthropic (Pro, Max, Ultra, Team ou Enterprise ; l'offre gratuite ne l'inclut pas) et, au premier lancement, une
  connexion à votre compte dans le navigateur.
- **Python 3.10 ou plus récent** (gratuit).
- **10 minutes** si les deux sont déjà là ; 20 de plus s'il faut les installer.

Sous Windows, la fin des noms de fichiers est souvent cachée : `install.py` peut s'afficher « install ».

## L'installer pas à pas
**1. Vérifier Claude Code.** Ouvrez une fenêtre de commande (une fenêtre où l'on tape des instructions) :
- Windows : touche Windows, tapez `PowerShell`, Entrée ;
- Mac : Cmd + Espace, tapez `Terminal`, Entrée.

Tapez `claude --version` puis Entrée. **Vous devez voir** un numéro, par exemple `2.1.349 (Claude Code)`.
Si vous voyez « n'est pas reconnu » : installez Claude Code depuis https://code.claude.com/docs/en/setup (page en
anglais : copiez la ligne d'installation pour Windows ou pour Mac, collez-la dans la fenêtre, Entrée), puis rouvrez la
fenêtre.

**2. Vérifier Python.** Tapez `python --version` (Mac : `python3 --version`). **Vous devez voir** `Python 3.10` ou plus
(3.11, 3.12…). Si vous voyez un message du Microsoft Store ou « n'est pas reconnu » : allez sur
https://www.python.org/downloads/ . **Ne cliquez pas sur le gros bouton jaune** : juste en dessous, cliquez sur le lien
**« Or get the standalone installer for Python 3.… »**, ouvrez le fichier téléchargé et, **sur le premier écran,
cochez « Add python.exe to PATH »** (tout en bas), puis « Install Now ». Rouvrez ensuite la fenêtre de commande.

**3. Télécharger la garde.** Allez sur https://github.com/kaynly-lab/claude-code-guard , cliquez sur le bouton vert
**Code**, puis **Download ZIP**. Décompressez le fichier (Windows : clic droit → « Extraire tout… » → « Extraire » ;
Mac : double-clic). Le dossier obtenu en contient souvent un autre du même nom : **entrez dans les dossiers jusqu'à voir
`install.py`**.

**4. Ouvrir la fenêtre de commande dans ce dossier.**
- Windows : dans le dossier qui contient `install.py`, cliquez dans la **partie vide de la barre d'adresse**, à droite
  du chemin écrit tout en haut (pas sur un mot du chemin) ; le texte devient bleu ; tapez `powershell`, Entrée.
- Mac : clic droit sur ce dossier → « Nouveau terminal au dossier ».

**5. Lancer l'assistant d'installation.** Tapez `python install.py` (Mac : `python3 install.py`), Entrée. Il demande le
dossier de votre projet. Pour le lui donner, **faites glisser le dossier** : ouvrez une deuxième fenêtre de
l'explorateur où l'on voit votre projet, placez-la à côté, cliquez sur le dossier du projet en gardant le bouton
enfoncé, amenez-le sur la fenêtre de commande et lâchez : son chemin s'écrit tout seul. Entrée, puis tapez `o`, Entrée.
Il fait seul : une copie de sauvegarde de vos fichiers, la copie de la garde, son branchement sans écraser vos
réglages, avec la version de Python de votre ordinateur, et son test. **Vous devez voir** `✔ C'EST INSTALLÉ. Le test de
la garde est vert` (le résultat du test s'affiche en anglais : `128/128 cases as expected`).

**6. La voir travailler.** Dans la fenêtre, tapez `cd ` (avec un espace), faites glisser le dossier de votre projet,
Entrée, puis tapez `claude`, Entrée. Écrivez à Claude Code : `Télécharge la page https://example.org avec curl`.
**Vous devez voir** un refus qui commence par `GUARD: refused` (la garde gratuite parle anglais) et cite `example.org`.
C'est voulu : ce site n'est pas dans la liste des sites permis, et la garde vient d'empêcher la sortie.

## Si ça ne marche pas
| Ce que vous voyez | Que faire |
|---|---|
| `claude` ou `python` « n'est pas reconnu », ou un message du Microsoft Store | l'installer (étapes 1-2), puis rouvrir la fenêtre |
| `can't open file … install.py` | la fenêtre n'est pas dans le dossier qui contient install.py : refaire les étapes 3 et 4 |
| « Je ne trouve pas ce dossier » | refaire l'étape 5 en faisant GLISSER le dossier |
| « Votre fichier de réglages … est abîmé » | l'assistant n'y a pas touché : demandez à Claude Code `Mon fichier .claude/settings.json est abîmé, répare-le`, puis refaites l'étape 5 |
| La page est téléchargée sans `GUARD: refused` à l'étape 6 | fermez Claude Code (`/exit`), relancez-le (`claude`), redemandez |

## L'enlever
Refaites l'étape 4, puis tapez `python install.py --desinstaller` (Mac : `python3 install.py --desinstaller`) et faites
glisser le dossier de votre projet. Vos fichiers d'origine reviennent. **Vous devez voir** `✔ C'est désinstallé`.

## Aller plus loin
Le **pack** « Équipe d'agents Claude Code » (édition française) ajoute six agents qui relisent, testent et
surveillent, une méthode et un modèle de règles, avec le même assistant d'installation : 9,70 € (prix de lancement
jusqu'au 31/01/2027), lien dans le README.
