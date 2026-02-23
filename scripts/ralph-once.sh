#!/bin/bash
# Ralph Once — Single supervised iteration (human-in-the-loop)
# Use this to review each step before proceeding.
#
# Usage: bash scripts/ralph-once.sh

set -e

PROGRESS_FILE="progress.txt"
PRD_FILE="PRD.md"
CLAUDE_MD="CLAUDE.md"

echo "🔍 Ralph Once — Single iteration (supervised)"
echo "Time: $(date)"
echo ""

claude \
  "@${CLAUDE_MD} @${PRD_FILE} @${PROGRESS_FILE}" \
  "You are working on MedCase AutoPub.
   
   1. Read progress.txt and find the FIRST incomplete task [ ]
   2. Show me your plan BEFORE writing any code (list files you'll create/modify)
   3. Wait for my approval (output: PLAN READY - awaiting approval)
   4. On re-run after approval: implement, test (pytest + mypy + ruff), commit, update progress.txt"

echo ""
echo "Review the plan above. Re-run after approval or make adjustments."
