# Claude Code guard — a PreToolUse hook that reduces the risk of your agent leaking secrets

[![guard check](https://github.com/kaynly-lab/claude-code-guard/actions/workflows/test.yml/badge.svg)](https://github.com/kaynly-lab/claude-code-guard/actions/workflows/test.yml)

A free, open extract from a team of Claude Code agents that runs a production site day to day
([Kaynly](https://kaynly.com/equipe-agents-ia?utm_source=github&utm_medium=readme&utm_campaign=kaynly-lab)).

An instruction like "never send a secret outside" can be forgotten as soon as a booby-trapped page asks for it. A
mechanism placed **before every tool call** cannot be forgotten. That is what this hook is.

**What it is, and what it is not.** It reduces the risk and blocks the most common dangerous actions. It is **not a
security boundary**: combine it with Claude Code's own permissions and an isolated environment (a container or a
sandbox without your real credentials). See "Known limits" below.

## What it refuses (5 rules, on the command text it can read)
1. **Sensitive files**: reading or editing `.env`, keys, `~/.ssh`, `~/.aws`, secrets files.
2. **Network exits**: any Bash command or web read toward a host that is not in `.claude/hooks/guard-hosts.txt`
   (raw IPs, misleading `user@host` tricks, forced resolution, here-docs included), when the destination can be read
   in the command text; inline code that names a socket or a raw network module is refused.
3. **Sending a sensitive file**, even to an allowed host.
4. **Irreversible actions** (selected patterns): wiping the root, force push (also behind `git -C`), `git reset --hard`.
5. **Self-protection**: the agent cannot edit the guard, its host list or `.claude/settings*.json`.

A guard that crashes **refuses**: any internal error returns the refusal code.

## Install (2 minutes)
1. Copy the `.claude/` folder of this repository into your project (merge with yours if you already have one).
2. Edit `.claude/hooks/guard-hosts.txt`: keep the hosts you need, add your own domain **by hand**.
3. Check it: `python3 -I .claude/hooks/test_guard.py` → `104/104 cases as expected` and `RESULT: OK`.

Needs Python 3.10+ and Claude Code. The same 104 cases, plus a check of the plugin packaging, run on every push, on Linux and Windows, with Python 3.10 and 3.13 (badge above). macOS: last verified on the previous release; not currently in CI. Windows: replace `python3` with `python` in `.claude/settings.json`.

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
   `104/105 cases as expected` and `RESULT: FAIL`. A new case you have never seen fail proves nothing.
3. Add the pattern to `ZONES_SENSIBLES` in `.claude/hooks/guard.py`: `"*/config/payment.json",`
   (the same list is used for file tools, Grep/Glob and the paths it can read in Bash commands).
4. Run the test again: `105/105 cases as expected`, `RESULT: OK`.

(Steps replayed on a copy of this repository on 18/12/2026, v2.2.1.)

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
- if `CLAUDE_CONFIG_DIR` moves your configuration out of `.claude/`, R5 does not protect it there.

It reduces a risk; it does not replace Claude Code's permissions, a firewall, an isolated environment, least-privilege
accounts or your own review. Keep the host list short. If `python3` is missing (on Windows, also the Store's
`python3` placeholder), the hook cannot run and Claude Code treats that as a non-blocking error: check
`python3 --version` once after installing. You, not the agent, disable or remove the plugin.

Found a way around it? Open an issue with the "Bypass report" template: each confirmed case becomes a test.

Changelog: v2.2.1 (18/12/2026) installable as a Claude Code plugin; R5 also protects `~/.claude/plugins/` (where a
plugin's own files live, for every plugin) and refuses `claude plugin disable|uninstall` from the agent; 104 cases. v2.2 (16/12/2026) hardened R2 and R4 after an automated review (inline code and
git options).

## Want the whole team?
- **The pack** (6 agents, this guard, the A/B/C control doctrine, the pre-change sheet, a guide to ten real incidents,
  French and English editions): [€9.70, launch price until 31 January 2027](https://buy.polar.sh/polar_cl_Lsyt1X5nD6w16cinXvkPaAKgZ3FUlPNnCjpSO2G2xBG).
- **The kit** (a ready-to-clone repository: Next.js site, one-command deploy with automatic rollback, backups that
  restore, monitoring, CI, 10 checks, the pack included): [€19.70, launch price until 31 January 2027](https://buy.polar.sh/polar_cl_bFZvtbj1gGNiKVd3UMrDyOzi9bT862LpT0VLS0kR1TV).

*En français* : cette garde est un crochet Claude Code qui refuse, avant chaque outil, de lire vos secrets ou de les
envoyer dehors. Installation ci-dessus ; le pack complet existe en édition française.

## Licence
MIT (see `LICENSE`). Written with the help of Claude. A Kaynly Lab template.
