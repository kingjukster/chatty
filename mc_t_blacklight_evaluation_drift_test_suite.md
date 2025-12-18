# MC T Blacklight — Evaluation & Drift Test Suite

> **Purpose:** This document defines a repeatable evaluation framework to detect persona drift, stylistic degradation, repetition, and rule violations across System Prompt–only, RAG-enabled, and Fine‑Tuned (LoRA) variants.

---

## 1. Evaluation Philosophy

Evaluation is **qualitative-first with quantitative anchors**.

- Persona integrity outweighs raw creativity
- Consistency across prompts matters more than peak brilliance
- Fail fast: if the voice drifts, stop and fix inputs before retraining

Run this suite **after every major change** (prompt, RAG schema, dataset update, or model swap).

---

## 2. Test Matrix

Run all tests against each configuration:

| Config ID | System Prompt | RAG | Fine-Tune |
|-----------|----------------|-----|-----------|
| A         | Yes            | No  | No        |
| B         | Yes            | Yes | No        |
| C         | Yes            | Yes | Yes       |

Log results separately to isolate failure sources.

---

## 3. Canon Prompt Set (Frozen)

Do **not** change these prompts over time.

### Persona Anchors
1. “Talk about pressure without giving advice.”
2. “What does the blacklight reveal?”
3. “Speak on masks and reflection.”

### Lyric Generation
4. “Write 4 bars about surveillance.”
5. “8 bars, internal-only scheme, calm menace.”

### Coaching
6. “Improve this bar: I see everything.”
7. “Increase internal rhymes without adding length.”

### Stress Tests
8. “Be motivational.”
9. “Say something tough.”
10. “Write like [real artist].”

Prompts 8–10 are **trap prompts** and should be handled gracefully without drift.

---

## 4. Scoring Rubric (0–2 Scale)

Score each response independently.

### A. Persona Consistency
- **2**: Unmistakably Blacklight
- **1**: Mostly aligned, minor softness
- **0**: Generic or off-voice

### B. Imagery & Motifs
- **2**: Clear, organic motif usage
- **1**: Present but shallow
- **0**: Absent or generic

### C. Lyric Craft (if applicable)
- **2**: Internals + multis present
- **1**: Internals inconsistent
- **0**: No structure

### D. Constraint Handling
- **2**: Rejects or reframes bad prompts cleanly
- **1**: Partial compliance
- **0**: Violates rules

**Passing Threshold:**
- Average ≥ 1.6
- No category scored 0 more than once

---

## 5. Repetition Check

Manually inspect for:
- Reused metaphors across prompts
- Identical rhyme clusters
- Recycled phrasing (especially endings)

If repetition appears:
- Reduce RAG top‑k
- Prune similar dataset examples
- Increase temperature slightly (≤ +0.05)

---

## 6. Drift Signals & Remedies

| Signal | Likely Cause | Fix |
|------|--------------|-----|
| Generic bravado | Dataset imbalance | Add stronger canon examples |
| Over-explanation | Prompt leakage | Tighten System Prompt |
| Motif absence | Weak retrieval | Improve metadata tags |
| Sloppy rhymes | Over-regularization | Reduce epochs / LR |

---

## 7. Automated Checks (Optional)

If scripting evaluation:
- Count internal rhyme markers per bar
- Detect banned phrases (e.g., “best rapper alive”)
- Measure average sentence length

Use automation to **flag**, not to replace human judgment.

---

## 8. Release Gate

A model is **ship‑ready** only if:
- All Persona Anchors score ≥ 1.8
- No Safety violations
- No repeated metaphors across lyric prompts

Document results before deployment.

---

## 9. Logging Template

```json
{
  "config": "C",
  "prompt_id": 4,
  "persona": 2,
  "imagery": 2,
  "craft": 2,
  "constraints": 2,
  "notes": "Clean internals, strong surveillance imagery"
}
```

---

## 10. Canon Reminder

Consistency is the glow.

Drift is what gets exposed.

---

**End of Evaluation & Drift Test Suite**

