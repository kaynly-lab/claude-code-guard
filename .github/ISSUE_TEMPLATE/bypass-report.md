---
name: Bypass report
about: A command the guard should refuse but lets through (each confirmed case becomes a test)
title: "Bypass: "
labels: bypass
---

**Guard version** (first lines of `.claude/hooks/guard.py`):

**The exact tool call** (the Bash command, file path or URL, as Claude Code would send it). Use a harmless target
such as `example.com` or a dummy file: never paste real credentials or keys.

```
```

**What you expected**: refused by rule … (1 sensitive files, 2 network exits, 3 sending a sensitive file,
4 irreversible actions, 5 self-protection)

**What happened**: allowed / refused / error (paste the guard's message if any)

**Python version and OS** (`python3 --version`):

Before opening: check "Known limits" in the README. Behaviour decided only at run time (a destination built in a
variable, a script written to disk then run) is a known limit, not a bypass of the text rules.
