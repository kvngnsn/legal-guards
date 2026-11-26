#!/bin/sh
# Copy legal-guards into a harvey-labs checkout as a harness skill.
# Usage: sh eval/install_into_lab.sh /path/to/harvey-labs
# The harness injects SKILL.md into the system prompt and copies scripts/ into each run's
# workspace at skills/legal-guards/scripts/. Re-run after editing the skill.
set -eu
LAB="${1:?usage: install_into_lab.sh /path/to/harvey-labs}"
HERE="$(cd "$(dirname "$0")/.." && pwd)"
DEST="$LAB/lab_core/harness/skills/legal-guards"
[ -d "$LAB/lab_core/harness/skills" ] || { echo "not a harvey-labs checkout: $LAB" >&2; exit 1; }
rm -rf "$DEST"
mkdir -p "$DEST/scripts"
cp "$HERE/SKILL.md" "$DEST/SKILL.md"
cp "$HERE/scripts/review_sheet.py" "$DEST/scripts/review_sheet.py"
echo "installed: $DEST"
echo "baseline: --skills docx pptx xlsx"
echo "guards:   --skills docx pptx xlsx legal-guards"
