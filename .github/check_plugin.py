#!/usr/bin/env python3
"""CI check of the plugin packaging (v2.2.1): the plugin's hook must start the SAME guard as the copy install, with the
same matcher, and the manifests must agree. A broken path would leave the guard OFF while the case tests stay green.
Run from the repository root: python -I .github/check_plugin.py  ->  RESULT: OK | FAIL"""
import json
import os
import re
import sys

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
erreurs = []


def lire(chemin):
    with open(os.path.join(RACINE, chemin), encoding="utf-8") as f:
        return json.load(f)


try:
    plugin, place = lire(".claude-plugin/plugin.json"), lire(".claude-plugin/marketplace.json")
    hooks, reglages = lire("hooks/hooks.json"), lire(".claude/settings.json")
except (OSError, ValueError) as e:
    print(f"FAIL: unreadable or invalid JSON: {e}")
    print("RESULT: FAIL")
    sys.exit(1)

h = hooks["hooks"]["PreToolUse"][0]
c = reglages["hooks"]["PreToolUse"][0]
if h["matcher"] != c["matcher"]:
    erreurs.append(f"plugin matcher {h['matcher']!r} differs from .claude/settings.json {c['matcher']!r}")
m = re.search(r"\$\{CLAUDE_PLUGIN_ROOT\}/([^\"'\s]+)", h["hooks"][0]["command"])
if not m or not os.path.isfile(os.path.join(RACINE, m.group(1))):
    erreurs.append(f"plugin hook does not point to an existing file: {h['hooks'][0]['command']!r}")
elif os.path.normpath(m.group(1)) != os.path.normpath(".claude/hooks/guard.py"):
    erreurs.append(f"plugin hook runs {m.group(1)}, not the guard of the copy install")
if not os.path.isfile(os.path.join(RACINE, ".claude/hooks/guard-hosts.txt")):
    erreurs.append("guard-hosts.txt missing next to guard.py")
noms = [p["name"] for p in place["plugins"]]
if plugin["name"] not in noms:
    erreurs.append(f"plugin name {plugin['name']!r} not listed in marketplace.json {noms}")
with open(os.path.join(RACINE, ".claude/hooks/guard.py"), encoding="utf-8") as f:
    entete = f.read(300)
v = re.search(r"\(v([\d.]+)\)", entete)
if not v or v.group(1) != plugin.get("version"):
    erreurs.append(f"version: guard.py header {v.group(1) if v else '?'} vs plugin.json {plugin.get('version')}")

for e in erreurs:
    print("FAIL:", e)
print(f"RESULT: {'OK' if not erreurs else 'FAIL'}")
sys.exit(0 if not erreurs else 1)
