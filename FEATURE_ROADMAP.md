# MC T Blacklight — Feature Roadmap

> **Strategic Priority Guide**  
> Features ranked by portfolio impact, persona alignment, and implementation feasibility.

---

## 🎯 Tier 1: High-Impact, High-Visibility (Implement First)

### 1. **Rhyme Analytics Dashboard** ⭐⭐⭐
**Status:** ✅ Foundation created (`analytics.py`)

**What It Does:**
- Real-time metrics: internal rhyme count, multisyllabic chains, syllable consistency
- Density score (0-1) showing technical proficiency
- Motif detection (Blacklight signature elements)

**Why It Matters:**
- **Portfolio Signal:** Demonstrates ML/NLP understanding
- **Persona Alignment:** Reinforces technical lyric focus
- **Differentiation:** Most lyric tools don't expose metrics

**Implementation:**
- ✅ Core analytics module created
- 🔄 Add UI widget in Qt app
- 🔄 Display metrics after each generation
- 🔄 Visual indicators (color-coded scores)

**Time Estimate:** 2-3 days

---

### 2. **Verse Refinement Loop** ⭐⭐⭐
**Status:** 🔄 Design phase

**What It Does:**
- Lock specific bars (don't regenerate)
- Regenerate only weak lines
- Sliders: aggression, abstraction, density
- A/B comparison view

**Why It Matters:**
- **Portfolio Signal:** Shows iterative design thinking
- **User Value:** Mirrors professional writing workflow
- **Demo-Ready:** Impressive in presentations

**Implementation:**
- Create verse editor widget
- Add "lock bar" functionality
- Implement selective regeneration
- Build comparison view

**Time Estimate:** 4-5 days

---

### 3. **Export Functionality** ⭐⭐
**Status:** ✅ Foundation created (`export.py`)

**What It Does:**
- One-click export: Markdown, PDF, social formats
- Preserves metadata (mode, intensity, etc.)
- Professional formatting

**Why It Matters:**
- **Practical Value:** Users can actually use outputs
- **Portfolio Signal:** Shows production thinking
- **Low Complexity:** High ROI

**Implementation:**
- ✅ Core export module created
- 🔄 Add export button to UI
- 🔄 Format selection dialog
- 🔄 Add reportlab to requirements

**Time Estimate:** 1-2 days

---

## 🎨 Tier 2: Brand Expression & Differentiation

### 4. **Blacklight Heatmap Visualization** ⭐⭐⭐
**Status:** 🔄 Design phase

**What It Does:**
- Visual "glow" overlay on lyrics
- Highlights: rhyme clusters, stress points, semantic density
- Interactive: hover for details

**Why It Matters:**
- **Brand Reinforcement:** Directly embodies "blacklight" concept
- **Visual Impact:** Memorable, shareable
- **Differentiation:** Unique visual signature

**Implementation:**
- Use QPainter for custom rendering
- Color-code by metric intensity
- Add hover tooltips

**Time Estimate:** 3-4 days

---

### 5. **Specialized Generation Modes** ⭐⭐
**Status:** 🔄 Design phase

**What It Does:**
- **Blacklight Mode:** Enforces density threshold, no filler
- **Cipher Mode:** Punchline-heavy, competitive cadence
- **Narrative Mode:** Story arc tracking

**Why It Matters:**
- **Persona Lock:** Reinforces brand identity
- **Technical Depth:** Shows prompt engineering skill

**Implementation:**
- Extend Mode enum
- Add mode-specific prompt sections
- Update UI mode selector

**Time Estimate:** 2-3 days

---

## 🧠 Tier 3: Intelligence & Memory

### 6. **Lyric Memory System** ⭐⭐
**Status:** 🔄 Design phase

**What It Does:**
- Track all generated verses per user
- Avoid self-plagiarism
- Maintain stylistic evolution
- Gradual complexity increase

**Why It Matters:**
- **ML Signal:** Shows production-grade thinking
- **User Value:** Prevents repetition

**Implementation:**
- Add generation history storage
- Implement similarity checking
- Track user progression

**Time Estimate:** 3-4 days

---

### 7. **Influence Blending Engine** ⭐
**Status:** 🔄 Design phase

**What It Does:**
- Weighted influence inputs (e.g., 40% MF DOOM, 30% Black Thought, 30% Blacklight)
- Demonstrates advanced prompt orchestration

**Why It Matters:**
- **Advanced Feature:** Shows deep understanding
- **Flexibility:** Allows experimentation

**Implementation:**
- Add influence weights to config
- Modify prompt generation
- Update UI with sliders

**Time Estimate:** 2-3 days

---

## 📊 Tier 4: Engineering Excellence

### 8. **Modular Pipeline Architecture** ⭐
**Status:** 🔄 Refactor opportunity

**What It Does:**
- Explicit stages: concept seeding → scaffolding → generation → scoring → selection
- Documented architecture

**Why It Matters:**
- **Interview Signal:** Shows architectural thinking
- **Maintainability:** Easier to extend

**Implementation:**
- Refactor chatbot.py into pipeline stages
- Add stage documentation
- Create pipeline diagram

**Time Estimate:** 3-5 days

---

### 9. **Enhanced Evaluation Harness** ⭐
**Status:** ✅ Basic suite exists

**What It Does:**
- Fixed prompt benchmarks
- Score distributions over time
- Regression detection

**Why It Matters:**
- **Production Signal:** Shows quality thinking
- **Monitoring:** Detects model drift

**Implementation:**
- Extend existing EvaluationSuite
- Add time-series tracking
- Create dashboard

**Time Estimate:** 2-3 days

---

## 🚀 Recommended Implementation Order

### Phase 1 (Week 1-2): Foundation
1. ✅ Rhyme Analytics (core module done, add UI)
2. ✅ Export Functionality (core module done, add UI)
3. Verse Refinement Loop (highest user value)

### Phase 2 (Week 3-4): Brand Expression
4. Blacklight Heatmap (visual signature)
5. Specialized Generation Modes (persona lock)

### Phase 3 (Week 5+): Advanced Features
6. Lyric Memory System
7. Influence Blending
8. Pipeline Refactor (if time permits)

---

## 💡 Quick Wins (Can Do Anytime)

- **Explain-the-Bar Toggle:** Technical breakdown for educational use
- **Album Cohesion Mode:** Shared motifs across multiple songs
- **API Endpoint:** Simple REST API for external integrations
- **Live Cipher Mode:** Time-boxed generation with rising difficulty

---

## 🎯 Portfolio Presentation Strategy

**For Interviews/Demos:**
1. Start with **Rhyme Analytics** — shows technical depth
2. Demo **Verse Refinement** — shows iterative design
3. Show **Blacklight Heatmap** — memorable visual signature
4. Mention **Evaluation Suite** — production-grade thinking

**Key Talking Points:**
- "Every feature reinforces the Blacklight persona"
- "Metrics make lyric quality measurable, not subjective"
- "The heatmap directly embodies the 'blacklight' concept"
- "Iterative refinement mirrors professional workflows"

---

## 📝 Notes

- **Don't add everything** — focus on 3-4 high-impact features
- **Quality over quantity** — polish beats feature count
- **Persona-first** — every feature should reinforce Blacklight identity
- **Documentation matters** — explain architectural decisions
