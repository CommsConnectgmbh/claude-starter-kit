#!/usr/bin/env bash
#
# install.sh — one command to install the core starter kit:
#   skills: see the Core skills list below
#   agents: see the Agents list below
#           legal-de, tax-de   (German legal/tax research — opt-out)
#   packs:  optional, reviewed third-party skills via kit.py (--packs)
#   hooks:  kit-guard.py       (active only when settings.json registers it)
#           stop-check.py, statusline.py, skill-finder.py (copied, you switch them on)
#   settings.json template     (only if you don't have one yet)
#
# Run from inside a clone of this repo:
#   ./install.sh                 # interactive — diffs before overwriting
#   ./install.sh --yes           # non-interactive core install, auto-overwrites skills/agents
#   ./install.sh --packs design,web  # also install skill packs (list: python3 kit.py list)
#   ./install.sh --with-pro      # also run pro/skills/install-pro-skills.sh
#   ./install.sh --no-agents     # skip the German legal/tax agents
#   ./install.sh --with-launcher # also drop a double-clickable Desktop launcher (Mac)
#
# Nothing in your ~/.claude/ is overwritten without a diff and a question (--yes
# answers yes). Replaced files are saved in ~/.claude/backups/ first. A skill,
# agent or hook that is itself a symlink is never written to.

set -euo pipefail

CLAUDE_DIR="${CLAUDE_DIR:-$HOME/.claude}"; CLAUDE_DIR="${CLAUDE_DIR%/}"
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

ASSUME_YES=""; WITH_PRO=""; NO_AGENTS=""; WITH_LAUNCHER=""; PACKS=""; PACKS_GIVEN=""
while [[ $# -gt 0 ]]; do
  case "$1" in
    --yes|-y)        ASSUME_YES=1 ;;
    --with-pro)      WITH_PRO=1 ;;
    --no-agents)     NO_AGENTS=1 ;;
    --with-launcher) WITH_LAUNCHER=1 ;;
    --packs)         [[ $# -ge 2 && "$2" != -* ]] || { echo "--packs needs a list, e.g. --packs design,web" >&2; exit 2; }
                     PACKS="$2"; PACKS_GIVEN=1; shift ;;
    --packs=*)       PACKS="${1#--packs=}"; PACKS_GIVEN=1 ;;
    *)               echo "Unknown option: $1" >&2; exit 2 ;;
  esac
  shift
done
# Checked here, before anything is written.
if [[ -n "$PACKS_GIVEN" && -z "${PACKS//[, ]/}" ]]; then
  echo "--packs needs a list, e.g. --packs design,web" >&2; exit 2
fi
# kit.py would read an entry such as --replace as one of its own options.
if [[ ",${PACKS// /}" == *,-* ]]; then
  echo "--packs takes pack or skill names, not options: $PACKS" >&2; exit 2
fi

if [[ -t 1 ]]; then
  GREEN=$'\033[0;32m'; CYAN=$'\033[0;36m'; YELLOW=$'\033[0;33m'; BOLD=$'\033[1m'; RESET=$'\033[0m'
else
  GREEN=""; CYAN=""; YELLOW=""; BOLD=""; RESET=""
fi

say()  { printf "%s\n" "$*"; }
sec()  { printf "\n%s%s%s\n" "$BOLD" "$*" "$RESET"; }
ok()   { printf "  %s✓%s %s\n" "$GREEN" "$RESET" "$*"; }
warn() { printf "  %s!%s %s\n" "$YELLOW" "$RESET" "$*"; }
ask()  { [[ "$ASSUME_YES" == "1" ]] && return 0; printf "%s?%s %s [y/N] " "$CYAN" "$RESET" "$*"; local r=""; read -r r || true; [[ "$r" =~ ^[Yy]$ ]]; }

mkdir -p "$CLAUDE_DIR/skills" "$CLAUDE_DIR/agents" "$CLAUDE_DIR/hooks"

# backup <path> — saves a file or directory outside the folders Claude loads
BACKUP_DIR="$CLAUDE_DIR/backups/starter-kit-$(date +%Y%m%d-%H%M%S)-$$"
backup() {
  local rel="${1#"$CLAUDE_DIR/"}"
  mkdir -p "$BACKUP_DIR/$(dirname "$rel")"
  cp -R "$1" "$BACKUP_DIR/$rel"
  say "  Saved your version: $BACKUP_DIR/$rel"
}

# install_skill <name> — copies a complete skill into ~/.claude
install_skill() {
  local name="$1"
  local src_dir="$SRC_DIR/skills/$name"
  local dst_dir="$CLAUDE_DIR/skills/$name"
  local src dst changed=""
  [[ -f "$src_dir/SKILL.md" ]] || { warn "Skill '$name' missing from repo — skipping."; return; }
  if [[ -L "$dst_dir" || -n "$(find "$dst_dir" -type l 2>/dev/null)" ]]; then
    warn "$name is or contains a symlink — leaving it alone."; return
  fi
  if [[ -d "$dst_dir" ]]; then
    while IFS= read -r -d '' src; do
      dst="$dst_dir/${src#"$src_dir/"}"
      if [[ -f "$dst" ]] && cmp -s "$dst" "$src"; then continue; fi
      changed=1
      if [[ -f "$dst" ]]; then
        diff -u "$dst" "$src" || true
      else
        say "  Add ${src#"$SRC_DIR/"}"
      fi
    done < <(find "$src_dir" -type f -print0)
    if [[ -z "$changed" ]]; then ok "$name already up-to-date."; return; fi
    ask "  Overwrite $name?" || { warn "Skipped $name."; return; }
    backup "$dst_dir"
  fi
  mkdir -p "$dst_dir"
  cp -R "$src_dir/." "$dst_dir/"
  ok "Installed skill: $name"
}

# install_file <label> <source> <target> — copies one file, diffs before overwriting
install_file() {
  local name="$1" src="$2" dst="$3"
  [[ -f "$src" ]] || { warn "'$name' missing from repo — skipping."; return; }
  if [[ -L "$dst" ]]; then warn "$name is a symlink — leaving it alone."; return; fi
  if [[ -f "$dst" ]]; then
    if diff -q "$dst" "$src" >/dev/null 2>&1; then ok "$name already up-to-date."; return; fi
    say "  Diff for $name:"; diff -u "$dst" "$src" || true
    ask "  Overwrite $name?" || { warn "Skipped $name."; return; }
    backup "$dst"
  fi
  cp "$src" "$dst"
  ok "Installed: $name"
}

install_agent() { install_file "$1" "$SRC_DIR/agents/$1.md" "$CLAUDE_DIR/agents/$1.md"; }

sec "Core skills"
say "  council  — 5-perspective decision helper"
say "  scrape   — read-only web data → clean JSON"
say "  skillify — codify a successful scrape into a reusable script"
say "  canary   — post-deploy monitoring (alerts on what changed vs a baseline)"
say "  hygiene  — strip invisible Unicode from text and metadata from images"
say "  app-security-check — check your own code against the ten holes AI-built apps ship with"
say "  verifizieren — verify completion with fresh evidence"
say "  debuggen — reproduce a defect and verify its fix"
say "  tdd — verify behavior with red and green test runs"
say "  review-feedback — validate and resolve existing review findings"
say "  unlazy — track and verify completion of larger tasks"
say "  grill — refine decisions in interactive rounds"
say "  web-design-guidelines — review UI code against bundled Vercel guidelines"
say "  property-based-testing — write and review property-based tests"
say "  design-regeln — review UI flows, states and interaction"
say "  ki-floskeln-de — review German prose for recurring filler phrases"
say "  skill-audit — measure your installed skills and find overlaps and faults"
say "  setup-check — check permissions, hooks, MCP servers and CLAUDE.md for risk and waste"
say "  ship — take a finished change to a reviewed pull request"
say "  founder-check — test demand, focus and likely failure before building"
say "  handoff — write down the state so a fresh session can continue"
for s in council scrape skillify canary hygiene app-security-check \
  verifizieren debuggen tdd review-feedback unlazy grill web-design-guidelines \
  property-based-testing design-regeln ki-floskeln-de skill-audit \
  setup-check ship founder-check handoff; do
  install_skill "$s"
done

sec "Agents"
say "  Review:  code-reviewer, security-reviewer, database-reviewer, test-reviewer, plan-critic"
say "  Work:    bug-hunter, build-fixer, simplifier, researcher"
say "  Check:   app-tester, fact-checker, docs-checker, release-checker"
say "  Skills:  skill-finder (names the installed skills that fit a plan)"
for a in code-reviewer security-reviewer database-reviewer test-reviewer plan-critic \
  bug-hunter build-fixer simplifier researcher \
  app-tester fact-checker docs-checker release-checker skill-finder; do
  install_agent "$a"
done

sec "Hooks"
say "  kit-guard  — stops skipped git hooks, force pushes, lost work, curl | bash, edits to linter configs"
say "  stop-check — runs your project check before Claude says done (you switch it on per project)"
say "  statusline — shows folder, branch, model and context use (you switch it on)"
say "  skill-finder — lets Claude look for fitting skills after planning (you switch it on, docs/16)"
for h in kit-guard.py stop-check.py statusline.py skill-finder.py; do
  install_file "$h" "$SRC_DIR/hooks/$h" "$CLAUDE_DIR/hooks/$h"
done
if [[ "$CLAUDE_DIR" != "$HOME/.claude" ]]; then
  warn "skill-finder works only from ~/.claude. In $CLAUDE_DIR its agent does not find its script, see docs/16-skill-finder.md."
fi

if [[ -z "$NO_AGENTS" ]]; then
  sec "German legal + tax research agents (--no-agents to skip)"
  say "  legal-de + tax-de — mandatory source citation, statutory disclaimers."
  if [[ "$ASSUME_YES" == "1" ]] || ask "  Install these?"; then
    for a in legal-de tax-de; do install_agent "$a"; done
  fi
fi

sec "settings.json template (only if you don't have one yet)"
if [[ -f "$CLAUDE_DIR/settings.json" ]]; then
  say "  You already have a settings.json. Not touching it. Diff against template:"
  diff "$CLAUDE_DIR/settings.json" "$SRC_DIR/settings.example.json" || true
elif [[ "$ASSUME_YES" == "1" ]] || ask "  Install fresh settings.json from template?"; then
  cp "$SRC_DIR/settings.example.json" "$CLAUDE_DIR/settings.json"
  ok "Installed settings.json: asks before acting, common secret files denied."
fi
# Report the guard as active only after a registered, working hook has blocked a test command.
guard_input='{"tool_name":"Bash","tool_input":{"command":"git commit --no-verify -m x"}}'
guard_rc=0; guard_says=""
if ! grep -q 'kit-guard.py' "$CLAUDE_DIR/settings.json" 2>/dev/null; then
  warn "kit-guard is copied but not active. Merge the \"hooks\" and \"deny\" blocks from settings.example.json to switch it on."
elif [[ "$CLAUDE_DIR" != "$HOME/.claude" ]] && grep -q '\$HOME/.claude/hooks/kit-guard.py' "$CLAUDE_DIR/settings.json"; then
  warn "kit-guard is not active: settings.json looks for it in ~/.claude/hooks. Change the path to $CLAUDE_DIR/hooks/kit-guard.py."
else
  guard_says=$(printf '%s' "$guard_input" | env -u KIT_GUARD_OFF python3 "$CLAUDE_DIR/hooks/kit-guard.py" 2>&1 >/dev/null) || guard_rc=$?
  # Exit 2 alone proves nothing: python3 also ends with 2 if the file is missing.
  if [[ "$guard_rc" == "2" && "$guard_says" == *"kit-guard [no-verify]"* ]]; then ok "kit-guard blocks a test command, and settings.json names it."
  else warn "kit-guard is registered but does not work (exit $guard_rc). Is python3 installed, and is $CLAUDE_DIR/hooks/kit-guard.py the file from this kit?"; fi
fi

if [[ -n "$PACKS" ]]; then
  sec "Skill packs"
  pack_args=()
  IFS=',' read -r -a pack_args <<< "${PACKS// /}"
  [[ "$ASSUME_YES" == "1" ]] && pack_args+=(--yes)
  python3 "$SRC_DIR/kit.py" --claude-dir "$CLAUDE_DIR" install "${pack_args[@]}" \
    || warn "Not every pack skill was installed. See the messages above."
fi

if [[ -n "$WITH_PRO" ]]; then
  sec "Pro skill layer"
  if [[ "$ASSUME_YES" == "1" ]]; then
    bash "$SRC_DIR/pro/skills/install-pro-skills.sh" --yes
  else
    bash "$SRC_DIR/pro/skills/install-pro-skills.sh"
  fi
fi

# Desktop launcher (Mac): double-clickable .command that starts claude in
# skip-permissions mode. Opt-in: --with-launcher or interactive prompt.
if [[ "$(uname -s)" == "Darwin" ]]; then
  desktop="$HOME/Desktop"
  src_launcher="$SRC_DIR/templates/desktop-launchers/start-claude.command"
  dst_launcher="$desktop/start-claude.command"
  if [[ -d "$desktop" && -f "$src_launcher" ]]; then
    install_it=""
    if [[ -n "$WITH_LAUNCHER" ]]; then
      install_it=1
    elif [[ "$ASSUME_YES" != "1" ]]; then
      sec "Desktop launcher (Mac)"
      say "  Drops a double-clickable start-claude.command on your Desktop."
      say "  Starts Claude Code with --dangerously-skip-permissions (no per-call prompts)."
      ask "  Install Desktop launcher?" && install_it=1
    fi
    if [[ -n "$install_it" ]]; then
      if [[ -f "$dst_launcher" ]] && ! diff -q "$dst_launcher" "$src_launcher" >/dev/null 2>&1; then
        warn "Desktop launcher already exists and differs — leaving it alone."
      else
        cp "$src_launcher" "$dst_launcher"
        chmod +x "$dst_launcher"
        ok "Installed Desktop launcher → $dst_launcher"
      fi
    fi
  fi
fi

sec "Manual steps"
say "  → Working rules for every project: adapt templates/CLAUDE.global.example.md to ~/.claude/CLAUDE.md."
say "  → More skills by topic: python3 kit.py list, then python3 kit.py install <pack or skill>."
say "  → Drop templates/CLAUDE.example.md into your project root as CLAUDE.md."
say "  → Read docs/04-the-daily-loop.md — how to actually drive Claude through a task."
say "  → Read docs/02-memory-system.md to understand auto-memory."
say "  → Optional Pro layer (autoplan, spec + obra skills): ./install.sh --with-pro"
say "  → Self-healing apps (synthetic user + fix-agent): see pro/self-heal/README.md + docs/05."
say "  → Let Claude file work in Linear (issue tracker): see docs/06-linear-issues.md."
say "  → Wire up MCPs (Linear / Sentry / Supabase, one line each): see docs/07-mcps.md."
say "  → Which third-party accounts unlock which skill: see docs/08-third-party-accounts.md."
say "  → Desktop launcher (Mac/Windows): see templates/desktop-launchers/README.md."
say "  → Star the repo if it helped: https://github.com/CommsConnectgmbh/claude-starter-kit"
