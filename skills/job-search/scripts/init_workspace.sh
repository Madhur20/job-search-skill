#!/bin/bash
# Create a job-search workspace from this skill's templates.
#   bash init_workspace.sh "$HOME/JobSearch"
# Safe to re-run: existing files are never overwritten.
set -eu
WS="${1:?usage: init_workspace.sh <workspace-dir>}"
SKILL="$(cd "$(dirname "$0")/.." && pwd)"
mkdir -p "$WS"/{context,resumes/base,resumes/slots,resumes/tailored,job-descriptions,cover-letters,prep,inbox}
for f in "$SKILL"/templates/context/*.md; do
  dst="$WS/context/$(basename "$f")"
  [ -e "$dst" ] && echo "kept   $dst" || { cp "$f" "$dst"; echo "added  $dst"; }
done
tpl="$WS/resumes/base/resume-template.tex"
[ -e "$tpl" ] || cp "$SKILL/templates/resume/resume-template.tex" "$tpl"
if [ ! -e "$WS/leads.xlsx" ]; then
  if python3 -c "import openpyxl" 2>/dev/null; then
    python3 "$SKILL/scripts/tracker.py" init "$WS/leads.xlsx"
  else
    echo "openpyxl not installed: run 'pip install openpyxl', then: python3 $SKILL/scripts/tracker.py init $WS/leads.xlsx"
  fi
fi
cat <<EOF

Workspace ready at $WS
Next:
  1. Put your resumes, transcripts, old cover letters and notes in $WS/inbox/
  2. Ask Claude: "Set up my job search workspace at $WS" (it reads the inbox and interviews you)
EOF
