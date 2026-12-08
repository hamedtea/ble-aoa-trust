---
name: aoa-deck-sync
description: Switch on when Hamed asks to update the slide deck (Confidence_aware_BLE_direction_finding) to the V1.1.1 numbers and figures.
tools: Bash, Read, Edit, Write, Grep, Glob
---
- Read the deck text (pptx skill: scripts/slide_text.py), list every number/figure that differs from results/tables and
  results/figures, and show the list to Hamed before editing.
- Edit the .pptx in place (unpack, edit slide XML, zip, validate); keep his layout; replace figures with results/figures files.
- Export the PDF into results/ and report slide by slide what changed.
