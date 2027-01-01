#!/usr/bin/env bash
# Skills injected at every session start. Each turns off with "stop <name>".
# Claude Code and Codex read plain stdout. Cursor needs --json: {"additional_context": "..."}.
# --subagent: Claude Code's SubagentStart. Subagents report to the main agent, not to the reader,
# so they get talk-is-cheap only, and agents that only search or read get nothing.
# you-get-me is followed by the user's profile, which lives outside the plugin so updates keep it.
PROFILE="${ONMYWATCH_PROFILE:-$HOME/.onmywatch/profile.md}"
rules() {
  for name in "$@"; do
    f="$(dirname "$0")/../skills/$name/SKILL.md"
    [ -f "$f" ] || continue
    echo "$(printf '%s' "$name" | tr '[:lower:]' '[:upper:]') MODE ACTIVE. The rules below apply to every reply. \"stop $name\" turns it off for this session."
    echo
    dir="$(cd "$(dirname "$f")" && pwd)"
    awk 'NR==1&&/^---/{fm=1;next} fm&&/^---/{fm=0;next} !fm' "$f" | sed -e "s#\`references/#\`$dir/references/#g" -e "s#~/.onmywatch/profile.md#$PROFILE#g"
    echo
    if [ "$name" = you-get-me ] && [ -s "$PROFILE" ]; then
      echo "PROFILE ($PROFILE):"
      echo
      cat "$PROFILE"
      echo
    fi
  done
}
case "$1" in
  --json)
    rules just-tell-me talk-is-cheap you-get-me | python3 -c 'import json,sys; print(json.dumps({"additional_context": sys.stdin.read()}))'
    ;;
  --subagent)
    agent=$(python3 -c 'import json,sys
try: print(json.load(sys.stdin).get("agent_type", ""))
except Exception: print("")')
    case "$agent" in
      Explore|web-fetch|statusline-setup|claude-code-guide) exit 0 ;;
    esac
    rules talk-is-cheap | python3 -c 'import json,sys; print(json.dumps({"hookSpecificOutput": {"hookEventName": "SubagentStart", "additionalContext": sys.stdin.read()}}))'
    ;;
  *)
    rules just-tell-me talk-is-cheap you-get-me
    ;;
esac
