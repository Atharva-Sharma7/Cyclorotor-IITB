---
name: feedback-report-tone
description: How the user wants the Stage 2 report written — confident, strengths-first, plain words, no placeholders, every claim backed by evidence
metadata:
  type: feedback
---

For the Stage 2 report, the user (2026-11-12) wants:
- no internal placeholders or version noise ("[[PENDING]]", "v19", "to do");
- professional formatting, with checked text width, alignment and placement;
- simple words;
- a confident, strengths-first tone: never "we failed", "couldn't check" or "weakness";
- proof attached for every claim, so that evaluators can't question it.

**Why:** the report is judged by a committee and defended in a viva. The team wants it to read as a clear, convincing pitch.
**How to apply:** frame open items as planned validation steps with mitigation already designed in. Frame Stage 1 → Stage 2 changes as "higher-fidelity analysis refined the estimate". Never invent or inflate numbers: the team signs an integrity declaration, and evaluators may ask for the files. The design name is CycloDrone-M2 (Stage 1 was CycloDrone-M1). Related: [[project-stage2-report-only]].

Margins (user, 2026-11-12 night): reported values must not sit close to the official limits. Keep a clear margin of error. Targets set: thrust ≥ 12.5 N vs ≥ 10 N; T/W ≥ 2.75 (2.8+ preferred) vs > 2.5; composites FOS ≥ 2, metals ≥ 1.5; vibration margins ≥ 10 %; motor current ≤ 80 % of rating; actuator ≥ 2×. Show a margin column in the compliance tables.

**Calibrate certainty (13 Nov 2026):** an external judge-style review gave 73/100 mainly for over-claiming. The user accepted its rules:
- Confident wording must be backed by completed evidence: "predicted to meet", not "Met"; "lower edge of the modelled band", not "conservative bound".
- Keep verification (mesh/time-step) separate from validation (vs measured data).
- Keep completed mitigations separate from planned tests; a fallback plan does not close a risk.
- A margin improvement counts only after CAD, kinematics and FEA have closed the loop.
- Keep one final configuration and one open-items list.
- Test the exact release zip from a clean extract.
