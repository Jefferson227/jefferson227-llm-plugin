#!/usr/bin/env bash
# Claude Code status line
# Segments: model name | current directory | git branch | context used % | session tokens in/out
# Example: claude-opus-5 | my-project | dev | 13% ctx | 42.1k in / 8.5k out
#
# The in/out token counts are cumulative totals for the entire session, summed
# from every API response recorded in the session's transcript file (not just
# the current context window snapshot, which resets after compaction and only
# reports the latest response's output tokens).

input=$(cat)

# --- Model name ---
model=$(echo "$input" | jq -r '.model.display_name // empty' | tr '[:upper:]' '[:lower:]' | tr ' ' '-')

# --- Current directory (basename) ---
dir=$(echo "$input" | jq -r '.workspace.current_dir // .cwd // empty')
dirname=""
[ -n "$dir" ] && dirname=$(basename "$dir")

# --- Git branch (skip optional locks so this never blocks on a locked repo) ---
branch=""
if [ -n "$dir" ] && git -C "$dir" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  branch=$(git --no-optional-locks -C "$dir" branch --show-current 2>/dev/null)
fi

# --- Context window used % ---
used_pct=$(echo "$input" | jq -r '.context_window.used_percentage // empty')

# --- Input/output token totals for the whole session ---
# Sum every assistant response's usage recorded in the transcript so the
# numbers reflect the entire session, not just the current context window
# (which is reset by compaction and only carries the latest response's
# output token count).
transcript_path=$(echo "$input" | jq -r '.transcript_path // empty')

input_tokens=""
output_tokens=""
if [ -n "$transcript_path" ] && [ -f "$transcript_path" ]; then
  totals=$(jq -c 'select(.type == "assistant" and .message.usage != null) | .message.usage' "$transcript_path" 2>/dev/null \
    | jq -s '{
        in: (map((.input_tokens // 0) + (.cache_creation_input_tokens // 0) + (.cache_read_input_tokens // 0)) | add // 0),
        out: (map(.output_tokens // 0) | add // 0)
      }' 2>/dev/null)
  input_tokens=$(echo "$totals" | jq -r '.in // empty')
  output_tokens=$(echo "$totals" | jq -r '.out // empty')
fi

# Fall back to the context-window snapshot if the transcript is missing/unreadable
[ -z "$input_tokens" ] && input_tokens=$(echo "$input" | jq -r '.context_window.total_input_tokens // empty')
[ -z "$output_tokens" ] && output_tokens=$(echo "$input" | jq -r '.context_window.total_output_tokens // empty')

# Format a raw token count as e.g. 4.2k or 1.3M (or plain number under 1000)
format_tokens() {
  local n="$1"
  if [ -z "$n" ]; then
    return
  fi
  if [ "$n" -ge 1000000 ] 2>/dev/null; then
    awk -v n="$n" 'BEGIN { printf "%.1fM", n / 1000000 }'
  elif [ "$n" -ge 1000 ] 2>/dev/null; then
    awk -v n="$n" 'BEGIN { printf "%.1fk", n / 1000 }'
  else
    printf '%s' "$n"
  fi
}

# --- Colors (ANSI, will appear dimmed in Claude Code status bar) ---
MAGENTA='\033[0;35m'
CYAN='\033[0;36m'
BLUE='\033[0;34m'
GREEN='\033[0;32m'
YELLOW='\033[0;33m'
RED='\033[0;31m'
RESET='\033[0m'
SEP='\033[0;37m | \033[0m'

parts=""

# model
if [ -n "$model" ]; then
  parts="${parts}${MAGENTA}${model}${RESET}"
fi

# current directory
if [ -n "$dirname" ]; then
  [ -n "$parts" ] && parts="${parts}${SEP}"
  parts="${parts}${CYAN}${dirname}${RESET}"
fi

# git branch
if [ -n "$branch" ]; then
  [ -n "$parts" ] && parts="${parts}${SEP}"
  parts="${parts}${BLUE}${branch}${RESET}"
fi

# context used
if [ -n "$used_pct" ]; then
  used_int=$(printf '%.0f' "$used_pct")
  if [ "$used_int" -ge 80 ]; then
    CTX_COLOR="$RED"
  elif [ "$used_int" -ge 50 ]; then
    CTX_COLOR="$YELLOW"
  else
    CTX_COLOR="$GREEN"
  fi
  [ -n "$parts" ] && parts="${parts}${SEP}"
  parts="${parts}${CTX_COLOR}${used_int}% ctx${RESET}"
fi

# token counts (input/output)
in_fmt=$(format_tokens "$input_tokens")
out_fmt=$(format_tokens "$output_tokens")
if [ -n "$in_fmt" ] || [ -n "$out_fmt" ]; then
  [ -n "$parts" ] && parts="${parts}${SEP}"
  parts="${parts}${YELLOW}${in_fmt:-0} in / ${out_fmt:-0} out${RESET}"
fi

printf "%b" "$parts"
