# Claude Code guard — a PreToolUse hook that stops your agent from leaking secrets

[![guard check](https://github.com/kaynly-lab/claude-code-guard/actions/workflows/test.yml/badge.svg)](https://github.com/kaynly-lab/claude-code-guard/actions/workflows/test.yml)

A free, open extract from a team of Claude Code agents that runs a production site day to day
([Kaynly](https://kaynly.com/equipe-agents-ia?utm_source=github&utm_medium=readme&utm_campaign=kaynly-lab)).

An instruction like "never send a secret outside" protects nothing: an agent can forget it as soon as a booby-trapped
page asks it to. A mechanism placed **before every tool call** does. That is what this hook is.

## What it refuses (5 rules)
1. **Sensitive files**: reading or editing `.env`, keys, `~/.ssh`, `~/.aws`, secrets files.
2. **Network exits**: any Bash command or web read toward a host that is not in `.claude/hooks/guard-hosts.txt`
   (raw IPs, misleading `user@host` tricks, forced resolution, here-docs included).
3. **Sending a sensitive file**, even to an allowed host.
4. **Irreversible actions**: wiping the root, force push.
5. **Self-protection**: the agent cannot edit the guard, its host list or `.claude/settings*.json`.

A guard that crashes **refuses** (it never fails open).

## Install (2 minutes)
1. Copy the `.claude/` folder of this repository into your project (merge with yours if you already have one).
2. Edit `.claude/hooks/guard-hosts.txt`: keep the hosts you need, add your own domain **by hand**.
3. Check it: `python3 -I .claude/hooks/test_guard.py` → `73/73 cases as expected` and `RESULT: OK`.

Needs Python 3.10+ and Claude Code. The same 73 cases run on every push, on Linux, Windows and macOS, with Python 3.10 and 3.13 (badge above). Windows: replace `python3` with `python` in `.claude/settings.json`.

Also included: `.claude/agents/reviewer.md`, a read-only Reviewer subagent that judges a change before you make it and
never fixes anything itself (the agent that acts is never the one that checks).

## Limits (said, not hidden)
The guard reduces a risk; it does not replace a firewall, least-privilege accounts or your own review. It judges the
command text it receives: keep the host list short.

## Want the whole team?
- **The pack** (6 agents, this guard, the A/B/C control doctrine, the pre-change sheet, a guide to ten real incidents,
  French and English editions): [€9.70, launch price until 31 January 2027](https://buy.polar.sh/polar_cl_Lsyt1X5nD6w16cinXvkPaAKgZ3FUlPNnCjpSO2G2xBG).
- **The kit** (a ready-to-clone repository: Next.js site, one-command deploy with automatic rollback, backups that
  restore, monitoring, CI, 10 checks, the pack included): [€19.70, launch price until 31 January 2027](https://buy.polar.sh/polar_cl_bFZvtbj1gGNiKVd3UMrDyOzi9bT862LpT0VLS0kR1TV).

*En français* : cette garde est un crochet Claude Code qui refuse, avant chaque outil, de lire vos secrets ou de les
envoyer dehors. Installation ci-dessus ; le pack complet existe en édition française.

## Licence
MIT (see `LICENSE`). Written with the help of Claude. A Kaynly Lab template.
