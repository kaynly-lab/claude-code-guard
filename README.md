# Claude Code guard — a PreToolUse hook that reduces the risk of your agent leaking secrets

[![guard check](https://github.com/kaynly-lab/claude-code-guard/actions/workflows/test.yml/badge.svg)](https://github.com/kaynly-lab/claude-code-guard/actions/workflows/test.yml)

**Guide en français : [LISEZMOI.md](LISEZMOI.md).**

A free, open extract from a team of Claude Code agents that runs a production site day to day
([Kaynly](https://kaynly.com/equipe-agents-ia?utm_source=github&utm_medium=readme&utm_campaign=kaynly-lab)).

An instruction like "never send a secret outside" can be forgotten as soon as a booby-trapped page asks for it. A
mechanism placed **before every tool call** cannot be forgotten. That is what this hook is.

**What it is, and what it is not.** It reduces the risk and blocks the most common dangerous actions. It is **not a
security boundary**: combine it with Claude Code's own permissions and an isolated environment (a container or a
sandbox without your real credentials). See "Known limits" below.

## Install it in 10 minutes — no experience needed
You need **Claude Code** (the version you use in a command window; it needs a **paid Anthropic plan** — Pro, Max,
Ultra, Team or Enterprise — and a browser login the first time) and **Python 3.10 or newer** (free). 10 minutes if both
are already there. After each step, you are told what you should see. On Windows, file names often hide their end:
`install.py` may show as "install".

1. **Check Claude Code.** Open a command window (Windows: press the Windows key, type `PowerShell`, Enter. Mac: Cmd +
   Space, type `Terminal`, Enter). Type `claude --version`, Enter. **You should see** a number like
   `2.1.349 (Claude Code)`. If you see "not recognized": install Claude Code from https://code.claude.com/docs/en/setup
   (copy the install line for Windows or Mac, paste it in the window, Enter) and reopen the window.
2. **Check Python.** Type `python --version` (Mac: `python3 --version`). **You should see** `Python 3.10` or higher. If
   you see a Microsoft Store message or "not recognized": go to https://www.python.org/downloads/ , **do not click the
   big yellow button**, click the link just below it, **"Or get the standalone installer for Python 3.…"**, open the
   file and, **on the first screen, tick "Add python.exe to PATH"** (at the bottom), then "Install Now"; reopen the
   window.
3. **Download the guard.** On this page, click the green **Code** button → **Download ZIP**. Unzip it (Windows:
   right-click → "Extract All…" → "Extract"; Mac: double-click). The folder often holds another folder of the same
   name: **go in until you see `install.py`**.
4. **Open a command window in that folder.** Windows: in the folder that holds `install.py`, click in the **empty part
   of the address bar**, to the right of the path at the top (not on a word of it); the text turns blue; type
   `powershell`, Enter. Mac: right-click the folder → "New Terminal at Folder".
5. **Run the assistant.** Type `python install.py` (Mac: `python3 install.py`), Enter. When it asks for your project
   folder, **drag it into the window**: open a second file-explorer window showing your project, put it next to the
   command window, click your project folder and keep the button pressed, move it over the command window, let go.
   Press Enter, then type `y`, Enter. It backs up your files, wires the guard without overwriting your settings, and
   runs the guard's test. **You should see** `✔ INSTALLED. The guard's test is green`.
6. **See it work.** Open Claude Code in your project (`cd `, drag the project folder, Enter, then `claude`) and write:
   `Download the page https://example.org with curl`. **You should see** a refusal starting with `GUARD: refused` that
   names `example.org`: that site is not in the allowed list, and the guard stopped the request.

**To remove it**: redo step 4, then `python install.py --uninstall` (Mac: `python3 install.py --uninstall`) and drag
your project folder: your original files come back. **Stuck?** Open an issue with the message you see, or read the
table below.

| What you see | What to do |
|---|---|
| `claude` or `python` "not recognized", or a Microsoft Store message | install it (steps 1-2), then reopen the window |
| `can't open file … install.py` | the window is not in the folder that holds install.py: redo steps 3-4 |
| "I cannot find this folder" | redo step 5 and DRAG the folder instead of typing |
| "Your settings file … is damaged" | it was not touched: ask Claude Code `My .claude/settings.json file is damaged, repair it`, then redo step 5 |
| The page is downloaded without `GUARD: refused` at step 6 | close Claude Code (`/exit`), start it again (`claude`), ask again |

---

# In detail (for the technically curious)

## What it refuses (5 rules, on the command text it can read)
1. **Sensitive files**: reading or editing `.env`, keys, `~/.ssh`, `~/.aws`, secrets files.
2. **Network exits**: any Bash command or web read toward a host that is not in `.claude/hooks/guard-hosts.txt`
   (raw IPs, misleading `user@host` tricks, forced resolution, here-docs included), when the destination can be read
   in the command text; inline code that names a socket or a raw network module is refused.
3. **Sending a sensitive file**, even to an allowed host.
4. **Irreversible actions** (selected patterns): wiping the root, force push (also behind `git -C`), `git reset --hard`.
5. **Self-protection**: the agent cannot edit the guard, its host list or `.claude/settings*.json`.

A guard that crashes **refuses**: any internal error returns the refusal code.

## Manual install (if you prefer to do it by hand)
1. Copy the `.claude/` folder of this repository into your project (merge with yours if you already have one).
2. Edit `.claude/hooks/guard-hosts.txt`: keep the hosts you need, add your own domain **by hand**.
3. Check it: `python3 -I .claude/hooks/test_guard.py` → `128/128 cases as expected` and `RESULT: OK`.

Needs Python 3.10+ and Claude Code. The same 128 cases, plus a check of the plugin packaging, run on every push, on Linux and Windows, with Python 3.10 and 3.13 (badge above). macOS: last verified on the previous release; not currently in CI. Windows: replace `python3` with `python` in `.claude/settings.json` (the assistant above does it for you).

### Or install it as a plugin (default host list)
In Claude Code, one line (Claude Code 2.1.275 or later):
```
/plugin install agent-guard --marketplace kaynly-lab/claude-code-guard
```
Older versions: `/plugin marketplace add kaynly-lab/claude-code-guard`, then `/plugin install agent-guard@kaynly-lab`.
Disable or remove it with `/plugin disable agent-guard@kaynly-lab` or `/plugin uninstall agent-guard@kaynly-lab`.
Know before you choose:
- The plugin runs the guard with the **default** `guard-hosts.txt`. A plugin's files are replaced at each update, so a
  host you add there by hand is lost: if you need your own hosts, use the copy install above.
- It calls `python3`. On Windows, if `python3 --version` answers with the Microsoft Store message, the hook cannot run
  and Claude Code treats that as a non-blocking error: the guard is then OFF. Use the copy install and `python`.
- Do not use both installs in the same project: each runs on its own (the guard would judge every call twice).

## Add a sensitive file of your own (with its test, failing first)
Your project has files the default list does not know (say `config/payment.json`). Do this **by hand**: the guard
refuses to let the agent edit itself (rule 5).
1. Add the case to `.claude/hooks/test_guard.py`, at the top of the `CAS` list:
   `("Read", {"file_path": "/home/me/project/config/payment.json"}, True, "MY CASE: read config/payment.json"),`
2. Run the test **before** touching the guard: `FAIL: MY CASE: read config/payment.json`, then
   `128/129 cases as expected` and `RESULT: FAIL`. A new case you have never seen fail proves nothing.
3. Add the pattern to `ZONES_SENSIBLES` in `.claude/hooks/guard.py`: `"*/config/payment.json",`
   (the same list is used for file tools, Grep/Glob and the paths it can read in Bash commands).
4. Run the test again: `129/129 cases as expected`, `RESULT: OK`.

(Steps replayed on a copy of this repository on 18/12/2026, v2.2.2.)

Also included (copy install only): `.claude/agents/reviewer.md`, a read-only Reviewer subagent that judges a change before you make it and
never fixes anything itself (the agent that acts is never the one that checks).

## Known limits (said, not hidden)
The guard judges the **text** of each command. Anything whose real effect is only decided when it runs can escape it:
- a destination or a command assembled at run time (variables, concatenation, encoding), or a script written to disk
  and then run;
- interpreters, wrappers or option spellings it does not know, and code that hands the work back to a shell;
- git behaviour set elsewhere (configuration files, aliases defined outside the command line);
- anything outside the tools it watches (connectors, other processes on your machine);
- in Bash, R5 knows a list of writing programs (`cp`, `mv`, `rm`, `tee`, `sed -i`, redirections…): PowerShell
  writers (`Set-Content`, `Remove-Item`…), a script, or a relative path after `cd` can still reach the guard's files;
- if `CLAUDE_CONFIG_DIR` moves your configuration out of `.claude/`, R5 does not protect it there;
- **PowerShell** (Windows without Git): the guard does not understand this language; it refuses outright dynamic
  or hidden constructs (`iex`, `cmd /c`, `$(…)`, `[Type]::`, here-strings…), then judges the rest as an ordinary
  command. It stops common mistakes, not a command built to get around it, nor always an ordinary command (for
  example a destination hidden in a variable).

It reduces a risk; it does not replace Claude Code's permissions, a firewall, an isolated environment, least-privilege
accounts or your own review. Keep the host list short. If `python3` is missing (on Windows, also the Store's
`python3` placeholder), the hook cannot run and Claude Code treats that as a non-blocking error: check
`python3 --version` once after installing. You, not the agent, disable or remove the plugin.

Found a way around it? Open an issue with the "Bypass report" template: each confirmed case becomes a test.

Changelog: v2.2.2 (18/12/2026) also judges the commands of Claude Code's PowerShell tool (used on
Windows without Git for Windows), with a prudence rule (dynamic or hidden PowerShell constructs refused), and
PowerShell writers in R5; the whole `.claude` folder protected; 128 cases; installation assistant `install.py`.
v2.2.1 (18/12/2026) installable as a Claude Code plugin; R5 also protects `~/.claude/plugins/` (where a
plugin's own files live, for every plugin) and refuses `claude plugin disable|uninstall` from the agent; 104 cases. v2.2 (16/12/2026) hardened R2 and R4 after an automated review (inline code and
git options).

## Want the whole team?
- **The pack** (6 agents, this guard, the A/B/C control doctrine, the pre-change sheet, a guide to ten real incidents,
  French and English editions): [€9.70, launch price until 31 January 2027](https://buy.polar.sh/polar_cl_Lsyt1X5nD6w16cinXvkPaAKgZ3FUlPNnCjpSO2G2xBG).
- **The kit** (a ready-to-clone repository: Next.js site, one-command deploy with automatic rollback, backups that
  restore, monitoring, CI, 10 checks, the pack included): [€19.70, launch price until 31 January 2027](https://buy.polar.sh/polar_cl_bFZvtbj1gGNiKVd3UMrDyOzi9bT862LpT0VLS0kR1TV).

*En français* : guide pas à pas dans [LISEZMOI.md](LISEZMOI.md) ; le pack complet existe en édition française.

## Licence
MIT (see `LICENSE`). Written with the help of Claude. A Kaynly Lab template.
