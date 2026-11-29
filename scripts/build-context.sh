#!/usr/bin/env bash
# يجمع لكل موضوع ملف context.md واحدًا: الموضوع، ثم ردود كل جولة وموجزها، ثم الخلاصة.
set -euo pipefail
cd "$(dirname "$0")/.."

for t in topics/*/; do
  [ -f "$t/topic.md" ] || continue
  out="$t/context.md"
  {
    echo "<!-- هذا الملف يُولَّد تلقائيًا. لا تعدّله يدويًا. -->"
    echo
    cat "$t/topic.md"
    for r in $(ls -d "$t"round-*/ 2>/dev/null | sort -V); do
      rn=$(basename "$r")
      echo
      echo "---"
      echo
      echo "# ${rn/round-/الجولة }"
      for f in $(ls "$r"*.md 2>/dev/null | grep -v '/summary\.md$' | sort); do
        echo
        echo "## رد: $(basename "$f" .md)"
        echo
        cat "$f"
      done
      if [ -f "${r}summary.md" ]; then
        echo
        echo "## موجز المدير"
        echo
        cat "${r}summary.md"
      fi
    done
    if [ -f "$t/synthesis.md" ]; then
      echo
      echo "---"
      echo
      cat "$t/synthesis.md"
    fi
  } > "$out"
done
