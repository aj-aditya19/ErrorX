#!/usr/bin/env bash
# Linux and Mac installer
set -e
BASE="${EXPLAIN_BASE:-https://raw.githubusercontent.com/aj-aditya19/error-explainer/main}"
DIR="$HOME/.error-explainer"

command -v python3 >/dev/null || { echo "Install Python 3 first: https://python.org"; exit 1; }
mkdir -p "$DIR"
for file in explain_shell.py explain_all.py; do
  curl -fsSL "$BASE/$file" -o "$DIR/$file"
done

case "$SHELL" in
  */zsh) RC="$HOME/.zshrc" ;;
  *) RC="$HOME/.bashrc" ;;
esac
# Add the auto-start line once, only for interactive terminals
grep -q "error-explainer" "$RC" 2>/dev/null || \
  echo '[[ $- == *i* ]] && python3 "$HOME/.error-explainer/explain_shell.py" # error-explainer' >> "$RC"

echo "Installed. Open a new terminal."
