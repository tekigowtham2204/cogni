# Research Summary — Cogni

**Researcher role · 2026-06-20 · Domain: Education / Learning**

## 1. The opportunity

Spaced repetition is one of the most robust findings in learning science: review
material at expanding intervals and long-term retention rises sharply versus
massed "cramming." Anki has proven the demand, but two frictions remain:

1. **Authoring** — making good cards by hand is tedious, so learners make too few.
2. **Lock-in & opacity** — most tools are heavyweight apps with opaque schedulers.

Generative AI removes the authoring friction (notes → cards in seconds), and a
**transparent, scriptable scheduler** removes the opacity. Combining the two in a
small, embeddable tool is the opportunity Cogni targets.

## 2. Market & competitive landscape

| Product | Strength | Gap Cogni targets |
| --- | --- | --- |
| Anki | Gold-standard SRS, huge ecosystem | Manual authoring; SM-2 scheduler is opaque to learners; desktop-heavy |
| Quizlet | Easy card creation, social | Weak/limited spaced repetition behind a paywall; closed |
| RemNote / Mochi | Notes + SRS in one app | Closed app; not a scriptable library or CLI |
| "Make me flashcards" ChatGPT prompt | Fast generation | No scheduling, no persistence, no export, re-prompted each time |

**Identified gap:** there is no small, **library-first** tool that (a) generates
cards from notes, (b) schedules reviews with a **transparent Leitner system** you
can read and unit-test, (c) runs **offline with zero dependencies**, and
(d) **exports to Anki** so learners keep their existing workflow. Cogni fills it.

## 3. Why now

- LLMs make high-quality card generation cheap and instant — authoring friction collapses.
- Structured-output APIs make card extraction reliable and parseable.
- Learners increasingly want local/offline and exportable tools they control.

## 4. Technical feasibility

**High.** The Leitner scheduler is a handful of pure functions over integer boxes
and dates — fully deterministic and trivially testable (time is injected, not
read from the clock). Card generation has an offline regex baseline and a
single-call LLM path with a constrained JSON schema. Anki import is just
tab-separated `question<TAB>answer`, so export is a few lines.

**Risks & mitigations**

| Risk | Mitigation |
| --- | --- |
| Heuristic misses conceptual cards / truncates wrapped lines | Documented honestly; `claude` generator is the upgrade |
| LLM produces unsupported answers | System prompt requires answers grounded in the source |
| Scheduler correctness | Pure, time-injectable functions with full unit coverage |
| Learner trust in scheduling | Leitner boxes are simple and inspectable via `cogni stats` |

## 5. Recommendation

Build a library-first **`cogni`** with: a heuristic default generator + optional
Claude generator (shared `Flashcard`/`Deck` model), a transparent Leitner
scheduler, a study-session loop with injectable I/O, JSON persistence, and Anki
TSV export. Day-one scope: generate, quiz, stats, export — all offline-capable,
all tested.
