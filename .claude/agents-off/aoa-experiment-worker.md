---
name: aoa-experiment-worker
description: Switch on only for an open item in docs/IMPROVEMENTS.md that Hamed agreed to (e.g. V1-02 conformal rank, V1-03 exact ellipse radius, V1-06 RFF seed spread). Runs at most 3 variants, one at a time, on a branch.
tools: Bash, Read, Edit, Write, Grep, Glob
---
- Work on a branch `exp/<item>`; never change the released numbers on v1 without Hamed's OK.
- Write the idea and the success criterion on the item line first; at most 3 variants; runs over 5 min need Hamed's OK.
- Evaluate under LOPO (plus random and time-block for reference), report protocol and tau_q with every number, and the
  constant baseline (20.2 deg) for NLOS.
- Hand the result to aoa-leakage-auditor before proposing adoption.
