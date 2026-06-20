# Cogni 🧠

**Turn your study notes into spaced-repetition flashcards** — then actually
remember them. Cogni generates question/answer cards from raw notes and schedules
your reviews with the proven **Leitner system**, so you study the cards you're
about to forget and skip the ones you already know.

Like its sibling tool, Cogni uses a **pluggable generator**:

| Generator | Needs a key? | When to use |
| --- | --- | --- |
| `heuristic` (default) | No | Runs fully offline. Deterministic. Great for CI, demos, quick decks. |
| `claude` | Yes (`ANTHROPIC_API_KEY`) | Richer "why/how" cards via the Anthropic API. |

Zero runtime dependencies in default mode. The whole test suite — including the
scheduler and a fake Claude client — runs with no network and no API key.

---

## Why this exists

The hard part of learning isn't making flashcards — it's reviewing them on the
right schedule and not wasting time on cards you've mastered. Spaced repetition
solves that, but most tools either lock you into a heavyweight app or make you
author every card by hand. Cogni does both halves: **generate** cards from notes
and **schedule** them with a transparent Leitner box system you can inspect,
script, and export to Anki. See [`docs/RESEARCH.md`](docs/RESEARCH.md) and
[`docs/PRD.md`](docs/PRD.md).

## Install

```bash
git clone https://github.com/tekigowtham2204/cogni
cd cogni
pip install -e .            # core, offline
pip install -e ".[claude]"  # add the Claude generator
pip install -e ".[dev]"     # add pytest
```

## Quick start

```bash
# 1. Generate a deck from your notes (offline)
cogni generate examples/biology_notes.txt -d bio.json -n "Biology"

# 2. See what's due and how mastery is distributed
cogni stats -d bio.json

# 3. Study the cards that are due (interactive)
cogni quiz -d bio.json

# 4. Export to Anki (tab-separated, import as Basic notes)
cogni export -d bio.json -o bio.tsv
```

Use the Claude generator for higher-quality cards:

```bash
export ANTHROPIC_API_KEY=sk-ant-...
cogni generate notes.txt -d deck.json --generator claude
```

### Library

```python
from cogni import generate_cards, Deck
from cogni.scheduler import review, due_cards
from cogni.storage import save_deck

deck = Deck(name="Biology", cards=generate_cards(open("notes.txt").read()))
save_deck(deck, "bio.json")

# Study loop (you control grading)
for card in due_cards(deck):
    print(card.question)
    # ...show answer, ask the learner...
    review(card, correct=True)   # promotes the card to the next Leitner box
```

## How the Leitner scheduler works

Cards live in numbered **boxes**. Each box has a fixed review interval:

| Box | Interval | Meaning |
| --- | --- | --- |
| 1 | 1 day | new / recently missed — see it tomorrow |
| 2 | 2 days | |
| 3 | 4 days | |
| 4 | 8 days | |
| 5 | 16 days | well-learned |

- **Correct answer** → promote one box (longer interval).
- **Wrong answer** → reset to box 1 (see it again tomorrow).

The scheduler is pure and **time-injectable** (`review(card, correct, today=...)`),
which is why the whole thing is deterministically unit-tested.

## How the heuristic generator works

The offline generator pulls Q/A pairs from two simple patterns:

- **Definition lines** — `Term: definition`, `Term - definition`, `Term — definition`
  → *"What is Term?"* / definition. Two-word "Topic — study notes" headings are skipped.
- **"X is/are/means Y" sentences** → *"What is X?"* / the sentence.

It's a dependable baseline, not magic: it reads line-by-line, so a definition
that wraps across two lines will be truncated, and it won't infer conceptual
questions. The `claude` generator handles those — richer cards, same API and
deck format. The honest split is the point.

## Project layout

```
cogni/
├── cogni/               # library package
│   ├── core.py          # generate_cards() + generator registry
│   ├── generator.py     # HeuristicGenerator (offline) + ClaudeGenerator
│   ├── scheduler.py     # Leitner boxes, intervals, due/review logic
│   ├── models.py        # Flashcard / Deck dataclasses
│   ├── quiz.py          # study-session loop (injectable I/O)
│   ├── storage.py       # JSON persistence + Anki TSV export
│   └── cli.py           # generate / quiz / stats / export
├── tests/               # pytest suite (offline; fake Claude client)
├── examples/            # sample study notes
└── docs/                # RESEARCH.md, PRD.md
```

## Tests

```bash
pip install -e ".[dev]"
pytest -q     # 23 passing, no network/key required
```

## License

MIT — see [LICENSE](LICENSE).
