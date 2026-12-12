#!/usr/bin/env bash
#
# install.sh — one command to install the core starter kit:
#   skills: see the Core skills list below
#   agents: legal-de, tax-de   (German legal/tax research — opt-out)
#   settings.json template     (only if you don't have one yet)
#
# Run from inside a clone of this repo:
#   ./install.sh                 # interactive — diffs before overwriting
#   ./install.sh --yes           # non-interactive core install, auto-overwrites skills/agents
#   ./install.sh --with-pro      # also run pro/skills/install-pro-skills.sh
#   ./install.sh --no-agents     # skip the German legal/tax agents
#   ./install.sh --with-launcher # also drop a double-clickable Desktop launcher (Mac)
#
# Nothing in your ~/.claude/ is overwritten without a diff (unless --yes).

set -euo pipefail

CLAUDE_DIR="${CLAUDE_DIR:-$HOME/.claude}"
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

ASSUME_YES=""; WITH_PRO=""; NO_AGENTS=""; WITH_LAUNCHER=""
for arg in "$@"; do
  case "$arg" in
    --yes|-y)        ASSUME_YES=1 ;;
    --with-pro)      WITH_PRO=1 ;;
    --no-agents)     NO_AGENTS=1 ;;
    --with-launcher) WITH_LAUNCHER=1 ;;
  esac
done

if [[ -t 1 ]]; then
  GREEN=$'\033[0;32m'; CYAN=$'\033[0;36m'; YELLOW=$'\033[0;33m'; BOLD=$'\033[1m'; RESET=$'\033[0m'
else
  GREEN=""; CYAN=""; YELLOW=""; BOLD=""; RESET=""
fi

say()  { printf "%s\n" "$*"; }
sec()  { printf "\n%s%s%s\n" "$BOLD" "$*" "$RESET"; }
ok()   { printf "  %s✓%s %s\n" "$GREEN" "$RESET" "$*"; }
warn() { printf "  %s!%s %s\n" "$YELLOW" "$RESET" "$*"; }
ask()  { [[ "$ASSUME_YES" == "1" ]] && return 0; printf "%s?%s %s [y/N] " "$CYAN" "$RESET" "$*"; read -r r; [[ "$r" =~ ^[Yy]$ ]]; }

mkdir -p "$CLAUDE_DIR/skills" "$CLAUDE_DIR/agents"

# install_skill <name> — copies a complete skill into ~/.claude
install_skill() {
  local name="$1"
  local src_dir="$SRC_DIR/skills/$name"
  local dst_dir="$CLAUDE_DIR/skills/$name"
  local src dst changed=""
  [[ -f "$src_dir/SKILL.md" ]] || { warn "Skill '$name' missing from repo — skipping."; return; }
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
  fi
  mkdir -p "$dst_dir"
  cp -R "$src_dir/." "$dst_dir/"
  ok "Installed skill: $name"
}

install_agent() {
  local name="$1"
  local src="$SRC_DIR/agents/$name.md" dst="$CLAUDE_DIR/agents/$name.md"
  [[ -f "$src" ]] || { warn "Agent '$name' missing from repo — skipping."; return; }
  if [[ -f "$dst" ]]; then
    if diff -q "$dst" "$src" >/dev/null 2>&1; then ok "$name already up-to-date."; return; fi
    say "  Diff for $name:"; diff -u "$dst" "$src" || true
    ask "  Overwrite $name?" || { warn "Skipped $name."; return; }
  fi
  cp "$src" "$dst"
  ok "Installed agent: $name"
}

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
for s in council scrape skillify canary hygiene app-security-check \
  verifizieren debuggen tdd review-feedback unlazy grill web-design-guidelines \
  property-based-testing design-regeln ki-floskeln-de; do
  install_skill "$s"
done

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
  ok "Installed settings.json with defaultMode = 'default' (safe choice)."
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
