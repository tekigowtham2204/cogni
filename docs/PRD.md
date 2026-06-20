# PRD — Cogni

**Product Manager role · 2026-06-20 · v0.1**

## 1. Problem statement

Learners know spaced repetition works but rarely use it well: authoring cards by
hand is tedious, and the tools that schedule reviews are heavyweight apps with
opaque algorithms that can't be embedded, scripted, or run offline on a learner's
own notes.

## 2. Goals & non-goals

**Goals**
- Generate question/answer flashcards from raw study notes.
- Schedule reviews with a **transparent, inspectable Leitner system**.
- Run **offline with zero dependencies** by default; offer a one-line Claude upgrade.
- Persist decks, track progress, and **export to Anki** so learners keep their workflow.

**Non-goals (v0.1)**
- Automatic answer grading (the learner self-grades; this is standard for SRS).
- A GUI / mobile app.
- Image, audio, or cloze-deletion card types.
- Importing Anki `.apkg` binaries (TSV export only, one direction).

## 3. User personas

| Persona | Need | How Cogni helps |
| --- | --- | --- |
| **Student "Aanya"** | Convert lecture notes into review cards fast | `cogni generate notes.txt` → deck in seconds |
| **Self-learner "Raj"** | Study efficiently, only what's due | `cogni quiz` surfaces due cards via Leitner |
| **Anki user "Mei"** | Keep her existing app but stop hand-authoring | `cogni export` → import the TSV into Anki |

## 4. Core features

1. **`generate_cards(text, generator=...)`** returning `Flashcard`s.
2. **Two generators** behind one interface: `heuristic` (offline) and `claude`.
3. **Leitner scheduler**: boxes 1–5 with fixed intervals; `review()` promotes/resets; `due_cards()` selects what to study; time-injectable for determinism.
4. **Study session** (`run_quiz`) with injectable I/O so it's testable and front-end-agnostic.
5. **Persistence & export**: JSON decks + Anki-compatible TSV export.
6. **CLI**: `generate`, `quiz`, `stats`, `export`.

## 5. Success metrics

| Metric | Target (v0.1) |
| --- | --- |
| Offline test suite | 100% passing with no network/key |
| Scheduler correctness | Promotion, reset, due-selection, and stats fully unit-tested |
| Time-to-first-deck | < 2 minutes from clone |
| Interoperability | Generated deck imports cleanly into Anki as Basic notes |

## 6. Acceptance criteria

- [x] `generate_cards(text)` produces deduped cards from definition lines and "X is Y" sentences.
- [x] Every new card starts in Leitner box 1 and is due immediately.
- [x] `review(card, correct=True)` promotes one box and reschedules; `correct=False` resets to box 1.
- [x] `due_cards()` returns only due cards, most-urgent (lowest box) first.
- [x] `run_quiz` grades against injected input, reschedules, and returns session stats.
- [x] Decks round-trip through JSON; `export` writes valid Anki TSV with escaped fields.
- [x] CLI provides `generate`, `quiz`, `stats`, `export`; empty input exits non-zero.
- [x] `generator="claude"` path is wired to `messages.create` with a JSON-schema output and unit-tested via a fake client.
- [x] Full `pytest` suite passes offline.

## 7. Out-of-scope / future

- SM-2 / FSRS scheduling option alongside Leitner.
- Cloze deletions and image-occlusion cards.
- Cross-device sync and a web UI.
- Confidence-aware grading (e.g. "easy/good/hard" buttons).
