#!/bin/bash
# Ralph Loop — Autonomous coding engine for MedCase AutoPub
# Based on the Ralph Wiggum technique (Geoffrey Huntley / Matt Pocock)
# Runs Claude Code in a loop, one task at a time, until PRD is complete.
#
# Usage: bash scripts/ralph-loop.sh
# Recommended: Run inside Docker sandbox for safety

set -e

MAX_ITERATIONS=30
PROGRESS_FILE="progress.txt"
PRD_FILE="PRD.md"
CLAUDE_MD="CLAUDE.md"

echo "🚀 Starting Ralph Loop for MedCase AutoPub"
echo "Max iterations: $MAX_ITERATIONS"
echo "Reading PRD from: $PRD_FILE"
echo "Progress file: $PROGRESS_FILE"
echo "-------------------------------------------"

for ((i=1; i<=MAX_ITERATIONS; i++)); do
  echo ""
  echo "📦 Ralph Iteration $i / $MAX_ITERATIONS"
  echo "Time: $(date)"

  # Run Claude with the task loop prompt
  OUTPUT=$(claude --print \
    "@${CLAUDE_MD} @${PRD_FILE} @${PROGRESS_FILE}" \
    "You are working on MedCase AutoPub, a HIPAA-adjacent medical case report pipeline.
     
     INSTRUCTIONS:
     1. Read progress.txt to find the FIRST incomplete task (marked [ ])
     2. Implement ONLY that one task — no scope creep
     3. Follow all rules in CLAUDE.md (type hints, async, tests, no PHI)
     4. Run: cd backend && pytest tests/ -v && mypy app/ && ruff check app/
     5. Fix ALL failures before committing
     6. Commit with: git commit -m 'feat(module): US-XXX description'
     7. Update progress.txt: change [ ] to [x] for completed task
     8. If ALL P0 tasks in progress.txt are marked [x], output exactly: <promise>COMPLETE</promise>
     
     IMPORTANT: Work on backend Python code first (P0 tasks). One task per iteration."
  )

  echo "$OUTPUT"

  # Check for completion signal
  if echo "$OUTPUT" | grep -q "<promise>COMPLETE</promise>"; then
    echo ""
    echo "🎉 Ralph Loop COMPLETE! All P0 tasks finished."
    echo "Run 'git log --oneline -20' to review commits."
    echo "Next step: Manual QA + integration tests + PR review."
    exit 0
  fi

  # Brief pause between iterations
  sleep 5
done

echo ""
echo "⚠️  Max iterations ($MAX_ITERATIONS) reached without COMPLETE signal."
echo "Check progress.txt and BLOCKER.md for status."
exit 1
