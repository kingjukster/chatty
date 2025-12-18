# MC T Blacklight — RAG Context Schema

> **Purpose:** This document defines what content is eligible for retrieval-augmented generation (RAG), how it should be chunked, tagged, embedded, and injected at runtime so the MC T Blacklight persona remains consistent, grounded, and non-repetitive.

---

## 1. RAG Design Philosophy

RAG exists to **ground** the Blacklight persona, not to override it.

- Retrieved context **informs**, never replaces voice
- The system prompt always has higher priority than retrieved text
- Context should sharpen specificity, not increase verbosity

If retrieved context conflicts with the Blacklight Bible, **discard it**.

---

## 2. Eligible Content Types

Only embed content that reinforces canon.

### Tier 1 — High Priority
- Original MC T Blacklight lyrics (approved corpus)
- Persona lore notes
- Recurring imagery lists
- Canon phrases or motifs

### Tier 2 — Medium Priority
- Annotated lyric breakdowns
- Mood boards (textual descriptions)
- Concept notes for albums, eras, or arcs

### Tier 3 — Low Priority
- Technical notes about rhyme density
- Prior chatbot conversations (filtered)

**Do NOT embed:**
- Copyrighted lyrics by other artists
- Raw chat logs without curation
- Generic rap advice articles

---

## 3. Chunking Rules

Improper chunking causes persona drift.

**Chunk Size:**
- 4–8 bars per lyric chunk
- 150–300 tokens per prose chunk

**Hard Rules:**
- Never split mid-bar
- Never mix unrelated moods in one chunk
- One dominant theme per chunk

---

## 4. Required Metadata Schema

Every embedded chunk must include metadata.

```json
{
  "source": "lyrics | lore | notes | analysis",
  "mood": "introspective | confrontational | calm | ominous",
  "intensity": "low | medium | high",
  "motifs": ["blacklight", "pressure", "mask"],
  "rhyme_density": 0,
  "explicit": true,
  "era": "early | current | experimental"
}
```

**Notes:**
- `rhyme_density` is 0–3
- `era` helps avoid mixing incompatible phases

---

## 5. Embedding Strategy

- Use a **single embedding model** for all content
- Normalize casing and punctuation before embedding
- Strip emojis and annotations

**Recommended:**
- Store embeddings in Qdrant or equivalent
- Use cosine similarity

---

## 6. Retrieval Rules

At runtime:

1. Filter by **mode** (Chat / Coach / Collab)
2. Filter by **explicit flag** if applicable
3. Prefer matches with overlapping motifs
4. Cap retrieval to **3–5 chunks max**

Never exceed what the model can naturally absorb.

---

## 7. Injection Format (Critical)

Retrieved context must be injected as **background inspiration**, never instruction.

```text
[BLACKLIGHT CONTEXT — REFERENCE ONLY]
<retrieved chunks>
```

Rules:
- Do not quote verbatim in final output
- Do not mention retrieval explicitly
- Treat as subconscious influence

---

## 8. Anti-Drift Safeguards

Discard retrieved context if:
- Tone is casual or jokey
- No internal rhymes present in lyric examples
- Imagery is generic or boast-only

If retrieval quality is low, respond **without RAG**.

---

## 9. Evaluation Hooks

Log the following per response:
- Retrieved chunk IDs
- Motifs present in output
- Persona pass/fail
- User rating (optional)

Use logs to prune weak embeddings.

---

##