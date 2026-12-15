#!/bin/bash
# Build one tailored resume slot and check it fits on one page.
#
#   bash build_resume.sh <workspace> <slot-number> "<Company>"
#
# Reads   <workspace>/resumes/slots/slot<N>.tex
# Writes  <workspace>/resumes/tailored/Slot <N> - <Company>/<RESUME_NAME>.pdf
# RESUME_NAME defaults to "Resume"; set it once, e.g. export RESUME_NAME="Jane_Doe_Resume".
# Omit <Company> to rebuild into the slot's existing folder. A slot that moves to a new
# company replaces the old folder, so the number of folders never grows past the number of slots.
#
# Needs a LaTeX engine: xelatex (MacTeX / TeX Live) or tectonic. Prints pages= and overfull=;
# a good build is pages=1 overfull=0.
set -u
WS="${1:?usage: build_resume.sh <workspace> <slot-number> \"<Company>\"}"
N="${2:?slot number required}"
COMPANY="${3:-}"
NAME="${RESUME_NAME:-Resume}"
SLOTS="$WS/resumes/slots"
TAILORED="$WS/resumes/tailored"
TEX="$SLOTS/slot${N}.tex"
[ -f "$TEX" ] || { echo "missing $TEX (copy a base resume there first)"; exit 1; }
mkdir -p "$TAILORED"
EXISTING="$(find "$TAILORED" -maxdepth 1 -type d \( -name "Slot ${N}" -o -name "Slot ${N} - *" \) | head -1)"
if [ -n "$COMPANY" ]; then OUT="$TAILORED/Slot ${N} - ${COMPANY}"
elif [ -n "$EXISTING" ]; then OUT="$EXISTING"
else echo "no folder for slot $N yet; pass the company name"; exit 1; fi

ENGINE="$(command -v xelatex || ls /Library/TeX/texbin/xelatex 2>/dev/null || command -v tectonic || true)"
[ -n "$ENGINE" ] || { echo "no xelatex or tectonic found; install MacTeX/TeX Live or tectonic"; exit 1; }
BUILD="$(mktemp -d)"
cd "$SLOTS" || exit 1
if [[ "$ENGINE" == *tectonic ]]; then
  "$ENGINE" --keep-logs --outdir "$BUILD" "slot${N}.tex" > /dev/null 2>&1
else
  "$ENGINE" -interaction=nonstopmode -halt-on-error -output-directory="$BUILD" "slot${N}.tex" > /dev/null
fi
STATUS=$?
LOG="$BUILD/slot${N}.log"
PAGES="$(tr -d '\n' < "$LOG" 2>/dev/null | grep -o -E '\([0-9]+ pages?' | tail -1 | grep -o -E '[0-9]+')"
OVER="$(grep -c '^Overfull' "$LOG" 2>/dev/null)"; OVER="${OVER:-0}"
echo "slot=$N exit=$STATUS pages=${PAGES:-unknown} overfull=$OVER"
grep -A1 '^Overfull' "$LOG" 2>/dev/null | cut -c1-120
if [ "$STATUS" -eq 0 ] && [ -f "$BUILD/slot${N}.pdf" ]; then
  if [ -n "$EXISTING" ] && [ "$EXISTING" != "$OUT" ]; then rm -rf "$EXISTING"; fi
  mkdir -p "$OUT"
  cp "$BUILD/slot${N}.pdf" "$OUT/${NAME}.pdf"
  echo "pdf=$OUT/${NAME}.pdf"
else
  grep -A3 '^!' "$LOG" 2>/dev/null | head -12
fi
rm -rf "$BUILD"
