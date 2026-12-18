#!/usr/bin/env python3
"""Assistant d'installation / installation assistant — Kaynly Lab (garde, pack). 18/12/2026.

Pour un débutant : il pose UNE question (le dossier de votre projet), fait une copie de sauvegarde, copie les fichiers,
branche la garde sans écraser vos réglages, choisit la bonne commande Python pour votre ordinateur, lance le test et
dit clairement si c'est installé. Il ne va jamais sur Internet et ne touche à rien en dehors du dossier choisi.
For a beginner: ONE question (your project folder), a backup copy, files copied, the guard wired in without overwriting
your settings, the right Python command for your computer, the test run, and a plain « installed » or not.

Usage : python installer.py            (ou : python installer.py "C:\\chemin\\du\\projet")
        python install.py --sur-place     (kit : le dépôt cloné EST le projet ; branche seulement la garde)
        python installer.py --desinstaller   /   --uninstall
        --en / --fr pour choisir la langue.
"""
from __future__ import annotations

import datetime as dt
import json
import locale
import re
import os
import shutil
import subprocess
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
ELEMENTS = [".claude/agents", ".claude/hooks", "modeles", "temoins", "templates", "checks", "GUIDE.md", "CLAUDE.md"]
MANIFESTE = ".claude/.installation-kaynly-lab.json"

TXT = {
    "fr": {
        "titre": "Assistant d'installation — {produit}",
        "py": "Python {v} trouvé : il faut Python 3.10 ou plus récent. Installez-le (python.org), puis relancez.",
        "question": ("Quel est le dossier de votre projet ?\n"
                     "  → Faites glisser le dossier de votre projet dans cette fenêtre, puis appuyez sur Entrée.\n"
                     "  (ou tapez son chemin)\n> "),
        "pas_dossier": "Je ne trouve pas ce dossier : {d}\nVérifiez le chemin et relancez.",
        "dans_archive": "Ce dossier est celui du produit lui-même. Choisissez le dossier de VOTRE projet.",
        "trop_large": ("Attention : « {d} » est un dossier très général (racine du disque ou dossier personnel).\n"
                       "Tapez OUI pour continuer quand même, ou Entrée pour arrêter : "),
        "plan": "Je vais installer dans : {d}\n{details}\nOn y va ? Tapez o puis Entrée (n pour annuler) : ",
        "sauve": "  • copie de sauvegarde de vos fichiers existants : {s}",
        "pas_sauve": "  • rien à sauvegarder (aucun fichier existant ne sera remplacé)",
        "copie": "  • fichiers ajoutés : {n}",
        "claude_md": "  • vous aviez déjà un CLAUDE.md : je le garde, et je pose celui du produit à côté ({f})",
        "branche": "  • garde branchée dans .claude/settings.json (vos autres réglages sont gardés)",
        "json_casse": ("Votre fichier de réglages (.claude/settings.json) est abîmé : je n'y touche pas, rien n'a été modifié.\n"
                       "Demandez à Claude Code : « Mon fichier .claude/settings.json est abîmé, répare-le », puis relancez."),
        "test": "Test de la garde en cours…",
        "ok": ("\n✔ C'EST INSTALLÉ. Le test de la garde est vert ({r}).\n\n"
               "Dernière vérification, dans Claude Code :\n"
               "  1. Ouvrez une NOUVELLE session Claude Code dans votre projet.\n"
               "  2. Écrivez : Télécharge la page https://example.org avec curl\n"
               "  3. Vous devez voir un refus qui commence par « {refus} ». C'est la garde qui travaille.\n"
               "Si un jour vous réinstallez ou changez Python, relancez cet assistant.\n"
               "Pour tout enlever plus tard : python {fichier} --desinstaller"),
        "ko": ("\n✘ Le test de la garde n'est PAS vert :\n{r}\n"
               "Vos fichiers d'origine sont dans la sauvegarde ci-dessus. Relancez l'assistant ; si ça recommence,\n"
               "écrivez-nous (adresse sur la page d'achat) en copiant ce message."),
        "annule": "Annulé : rien n'a été modifié.",
        "lien": ("Un dossier de votre projet (.claude ou un de ses sous-dossiers) est un lien vers un autre endroit de\n"
                 "votre ordinateur : par prudence je n'installe rien. Rien n'a été modifié."),
        "venv": "  • attention : ce Python est celui d'un environnement virtuel ; si vous le supprimez, relancez l'assistant",
        "ignore": "  • ignoré (chemin hors du projet ou sauvegarde inattendue) : {r}",
        "rien_a_enlever": "Je ne trouve pas d'installation faite par cet assistant dans ce dossier : rien à enlever.",
        "enleve": ("✔ C'est désinstallé : {n} fichier(s) retiré(s), garde débranchée, vos fichiers d'origine remis.\n"
                   "Relancez Claude Code : la garde ne répondra plus."),
    },
    "en": {
        "titre": "Installation assistant — {produit}",
        "py": "Python {v} found: Python 3.10 or newer is needed. Install it (python.org), then run this again.",
        "question": ("Which folder is your project?\n"
                     "  → Drag your project folder into this window, then press Enter.\n"
                     "  (or type its path)\n> "),
        "pas_dossier": "I cannot find this folder: {d}\nCheck the path and run this again.",
        "dans_archive": "This is the product's own folder. Choose YOUR project's folder.",
        "trop_large": ("Careful: « {d} » is a very general folder (disk root or your home folder).\n"
                       "Type YES to go on anyway, or Enter to stop: "),
        "plan": "I will install into: {d}\n{details}\nGo ahead? Type y then Enter (n to cancel): ",
        "sauve": "  • backup copy of your existing files: {s}",
        "pas_sauve": "  • nothing to back up (no existing file will be replaced)",
        "copie": "  • files added: {n}",
        "claude_md": "  • you already had a CLAUDE.md: I keep it, and put the product's one next to it ({f})",
        "branche": "  • guard wired into .claude/settings.json (your other settings are kept)",
        "json_casse": ("Your settings file (.claude/settings.json) is damaged: I do not touch it, nothing was changed.\n"
                       "Ask Claude Code: « My .claude/settings.json file is damaged, repair it », then run this again."),
        "test": "Running the guard's test…",
        "ok": ("\n✔ INSTALLED. The guard's test is green ({r}).\n\n"
               "Last check, in Claude Code:\n"
               "  1. Open a NEW Claude Code session in your project.\n"
               "  2. Type: Download the page https://example.org with curl\n"
               "  3. You must see a refusal starting with « {refus} ». That is the guard at work.\n"
               "If one day you reinstall or change Python, run this assistant again.\n"
               "To remove everything later: python {fichier} --uninstall"),
        "ko": ("\n✘ The guard's test is NOT green:\n{r}\n"
               "Your original files are in the backup above. Run the assistant again; if it happens again,\n"
               "write to us (address on the purchase page) and paste this message."),
        "annule": "Cancelled: nothing was changed.",
        "lien": ("A folder of your project (.claude or one of its sub-folders) is a link to another place on your\n"
                 "computer: to be safe I install nothing. Nothing was changed."),
        "venv": "  • careful: this Python belongs to a virtual environment; if you delete it, run the assistant again",
        "ignore": "  • skipped (path outside the project or unexpected backup): {r}",
        "rien_a_enlever": "I find no installation made by this assistant in this folder: nothing to remove.",
        "enleve": ("✔ Uninstalled: {n} file(s) removed, guard unwired, your original files put back.\n"
                   "Restart Claude Code: the guard will no longer answer."),
    },
}


def langue(argv: list[str]) -> str:
    if "--en" in argv or "--uninstall" in argv:
        return "en"
    if "--fr" in argv or "--desinstaller" in argv:
        return "fr"
    if (ICI / ".claude" / "hooks" / "garde.py").exists():
        return "fr"
    try:
        loc = (locale.getlocale()[0] or os.environ.get("LANG", "")).lower()
    except Exception:  # noqa: BLE001
        loc = ""
    return "fr" if loc.startswith(("fr", "french")) else "en"


def garde_du_produit() -> tuple[str, str]:
    """(fichier de la garde, fichier de son test) selon le produit posé à côté de l'assistant."""
    for g, t in (("garde.py", "test_garde.py"), ("guard.py", "test_guard.py")):
        if (ICI / ".claude" / "hooks" / g).exists():
            return g, t
    raise SystemExit("Produit incomplet : .claude/hooks/garde.py (ou guard.py) introuvable à côté de l'assistant.")


def nettoyer_chemin(s: str) -> Path:
    s = s.strip().strip('"').strip("'").replace("\\ ", " ")       # glisser-déposer : guillemets, espaces échappés (macOS)
    return Path(os.path.expanduser(s)).resolve()


def branchement(nom_garde: str) -> dict:
    """FORME EXÉCUTABLE (doc officielle des crochets, lue le 18/12/2026) : « command » = le Python QUI LANCE
    l'assistant, en chemin complet ; « args » = ses arguments ; AUCUN interpréteur de commandes. Sous Windows sans Git,
    Claude Code passerait une commande texte à PowerShell, qui ne la comprend pas (lecteur débutant, 18/12) : la garde
    serait éteinte, ou bloquerait tout. Cette forme marche avec ou sans Git, sous Windows, macOS et Linux."""
    # -X utf8 : sous Windows, sans lui, la garde écrit son refus dans l'ancien codage de Windows et Claude Code
    # affiche « GARDE : refus� » (vu le 18/12) ; avec lui, « GARDE : refusé ».
    return {"command": sys.executable, "args": ["-X", "utf8", "-I", "${CLAUDE_PROJECT_DIR}/.claude/hooks/" + nom_garde]}


def est_notre_entree(e: dict) -> bool:
    def texte(h):
        return " ".join([h.get("command") or ""] + [str(a) for a in (h.get("args") or [])]).replace("\\", "/")
    return any(("/.claude/hooks/garde.py" in texte(h) or "/.claude/hooks/guard.py" in texte(h))
               for h in e.get("hooks", []) if isinstance(h, dict))


def entree_produit() -> dict:
    d = json.loads((ICI / ".claude" / "settings.json").read_text(encoding="utf-8"))
    return d["hooks"]["PreToolUse"][0]


def lire_reglages(f: Path) -> dict | None:
    if not f.exists():
        return {}
    try:
        d = json.loads(f.read_text(encoding="utf-8-sig") or "{}")
        return d if isinstance(d, dict) else None
    except ValueError:
        return None


def dans_le_projet(cible: Path, p: Path) -> bool:
    """Sécurité 18/12 : vrai seulement si p, liens symboliques résolus, reste DANS le projet."""
    racine = cible.resolve()
    try:
        r = p.resolve()
    except OSError:
        return False
    return r == racine or racine in r.parents


SAUVEGARDE_MOTIF = re.compile(r"\.sauvegarde-avant-installation-\d{8}-\d{6}")


def fichiers_a_poser(cible: Path) -> list[tuple[Path, Path]]:
    """(source, destination) de chaque fichier ; CLAUDE.md existant ⇒ celui du produit va à côté."""
    paires = []
    for el in ELEMENTS:
        src = ICI / el
        if not src.exists():
            continue
        for f in ([src] if src.is_file() else sorted(p for p in src.rglob("*") if p.is_file() and "__pycache__" not in p.parts)):
            rel = f.relative_to(ICI)
            dest = cible / rel
            if rel.as_posix() == "CLAUDE.md" and dest.exists():
                dest = cible / "CLAUDE.produit.md"
            paires.append((f, dest))
    return paires


def installer(cible: Path, L: dict, demander=input, sur_place: bool = False) -> int:
    """sur_place : le produit EST le projet (kit cloné) : rien à copier, on branche seulement la garde."""
    nom_garde, nom_test = garde_du_produit()
    reglages_f = cible / ".claude" / "settings.json"
    reglages = lire_reglages(reglages_f)
    if reglages is None:
        print(L["json_casse"])
        return 2
    paires = [] if sur_place else fichiers_a_poser(cible)
    avant = json.loads((cible / MANIFESTE).read_text(encoding="utf-8")) if (cible / MANIFESTE).exists() else None
    deja_a_nous = set(avant["poses"]) if avant else set()                  # réinstallation : nos fichiers ne sont
    deja_sauves = dict(avant.get("remplaces", {})) if avant else {}         # pas « les vôtres » (témoin du 18/12)
    if isinstance(avant and avant.get("remplaces"), list):
        deja_sauves = {r: avant.get("sauvegarde") for r in avant["remplaces"]}
    remplaces = [d for d in [d for _, d in paires] + ([reglages_f] if reglages_f.exists() else [])
                 if d.exists() and d.relative_to(cible).as_posix() not in deja_a_nous | set(deja_sauves)
                 and not (d == reglages_f and avant)]
    if any(not dans_le_projet(cible, d) for _, d in paires) or not dans_le_projet(cible, reglages_f):
        print(L["lien"])
        return 2
    details = [L["copie"].format(n=len(paires))]
    if sys.prefix != sys.base_prefix:
        details.append(L["venv"])
    if any(d.name == "CLAUDE.produit.md" for _, d in paires):
        details.append(L["claude_md"].format(f="CLAUDE.produit.md"))
    details.append(L["branche"])
    rep = demander(L["plan"].format(d=cible, details="\n".join(details))).strip().lower()
    if rep not in ("o", "oui", "y", "yes"):
        print(L["annule"])
        return 1
    horodate = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    sauvegarde = cible / f".sauvegarde-avant-installation-{horodate}"
    if remplaces:
        for f in remplaces:
            d = sauvegarde / f.relative_to(cible)
            d.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, d)
        (sauvegarde / ".gitignore").write_text("*\n", encoding="utf-8")       # Sécurité 18/12 : peut contenir
        print(L["sauve"].format(s=sauvegarde))                                 # d'anciens réglages : jamais dans git
    else:
        print(L["pas_sauve"])
    poses = []
    for src, dest in paires:
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
        poses.append(dest.relative_to(cible).as_posix())
    entree = entree_produit()
    crochet = {k: v for k, v in entree["hooks"][0].items() if k not in ("command", "args", "shell")}
    entree["hooks"][0] = {**crochet, **branchement(nom_garde)}
    pre = reglages.setdefault("hooks", {}).setdefault("PreToolUse", [])
    pre[:] = [e for e in pre if not (isinstance(e, dict) and est_notre_entree(e))] + [entree]
    reglages_f_existait = reglages_f.exists()
    reglages_f.parent.mkdir(parents=True, exist_ok=True)
    reglages_f.write_text(json.dumps(reglages, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    json.loads(reglages_f.read_text(encoding="utf-8"))                       # relu : JSON valide
    sauves = {**deja_sauves, **{f.relative_to(cible).as_posix(): sauvegarde.name for f in remplaces}}
    (cible / MANIFESTE).write_text(json.dumps({
        "date": horodate, "poses": sorted(deja_a_nous | set(poses)), "remplaces": sauves,
        "reglages_crees": (avant or {}).get("reglages_crees", not reglages_f_existait)}, indent=1), encoding="utf-8")
    print(L["test"])
    r = subprocess.run([sys.executable, "-I", str(cible / ".claude" / "hooks" / nom_test)],
                       capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=300)
    fin = (r.stdout or "").strip().splitlines()[-2:]
    if r.returncode == 0:
        refus = "GARDE : refusé" if nom_garde == "garde.py" else "GUARD: refused"   # tel que la garde l'écrit
        print(L["ok"].format(r=" ".join(fin), fichier=Path(__file__).name, refus=refus))
        return 0
    print(L["ko"].format(r="\n".join((r.stdout or "").strip().splitlines()[-8:] + (r.stderr or "").strip().splitlines()[-4:])))
    return 3


def desinstaller(cible: Path, L: dict) -> int:
    m = cible / MANIFESTE
    if not m.exists():
        print(L["rien_a_enlever"])
        return 1
    man = json.loads(m.read_text(encoding="utf-8"))
    n = 0
    for rel in man["poses"]:
        f = cible / rel
        if not dans_le_projet(cible, f):                                    # manifeste modifié : jamais hors du projet
            print(L["ignore"].format(r=rel))
            continue
        if f.exists():
            f.unlink()
            n += 1
    reglages_f = cible / ".claude" / "settings.json"
    remplaces = man.get("remplaces", {})
    if isinstance(remplaces, list):
        remplaces = {r: man.get("sauvegarde") for r in remplaces}
    for rel, dossier in remplaces.items():                                  # vos fichiers d'origine reviennent
        if not (dossier and SAUVEGARDE_MOTIF.fullmatch(dossier) and dans_le_projet(cible, cible / rel)
                and dans_le_projet(cible, cible / dossier / rel)):
            print(L["ignore"].format(r=rel))
            continue
        if (cible / dossier / rel).exists():
            (cible / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(cible / dossier / rel, cible / rel)
    if ".claude/settings.json" not in remplaces and reglages_f.exists():
        d = lire_reglages(reglages_f) or {}
        pre = d.get("hooks", {}).get("PreToolUse", [])
        d.setdefault("hooks", {})["PreToolUse"] = [e for e in pre if not (isinstance(e, dict) and est_notre_entree(e))]
        if not d["hooks"]["PreToolUse"]:
            del d["hooks"]["PreToolUse"]
        if not d["hooks"]:
            del d["hooks"]
        if d:
            reglages_f.write_text(json.dumps(d, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        else:
            reglages_f.unlink()
    for dossier in sorted({(cible / p).parent for p in man["poses"]}, key=lambda p: len(p.parts), reverse=True):
        try:
            dossier.rmdir()                                                  # seulement s'il est vide
        except OSError:
            pass
    m.unlink()
    print(L["enleve"].format(n=n))
    return 0


def main(argv: list[str] | None = None, demander=input) -> int:
    argv = sys.argv[1:] if argv is None else argv
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    L = TXT[langue(argv)]
    produit = "pack" if (ICI / "GUIDE.md").exists() else "garde / guard"
    print(L["titre"].format(produit=produit) + "\n")
    if sys.version_info < (3, 10):
        print(L["py"].format(v=".".join(map(str, sys.version_info[:3]))))
        return 2
    chemins = [a for a in argv if not a.startswith("--")]
    sur_place = "--sur-place" in argv or "--in-place" in argv
    cible = ICI if sur_place else nettoyer_chemin(chemins[0] if chemins else demander(L["question"]))
    if not cible.is_dir():
        print(L["pas_dossier"].format(d=cible))
        return 2
    if not sur_place and (cible == ICI or ICI in cible.parents):
        print(L["dans_archive"])
        return 2
    if cible == Path(cible.anchor) or cible == Path.home():
        if demander(L["trop_large"].format(d=cible)).strip().lower() not in ("oui", "yes"):
            print(L["annule"])
            return 1
    if "--desinstaller" in argv or "--uninstall" in argv:
        return desinstaller(cible, L)
    return installer(cible, L, demander, sur_place)


if __name__ == "__main__":
    sys.exit(main())
