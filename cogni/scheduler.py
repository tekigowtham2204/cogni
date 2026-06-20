"""Leitner spaced-repetition scheduling — deterministic and time-injectable.

The Leitner system sorts cards into numbered boxes. A correct answer promotes a
card to the next box (longer interval); a wrong answer sends it back to box 1.
Each box has a fixed review interval in days.
"""
from __future__ import annotations

from datetime import date, timedelta

from .models import Deck, Flashcard

# Box -> days until next review. Box 1 reviews daily; mastery slows growth.
INTERVALS_DAYS = {1: 1, 2: 2, 3: 4, 4: 8, 5: 16}
MAX_BOX = max(INTERVALS_DAYS)


def _today(today: date | None) -> date:
    return today if today is not None else date.today()


def interval_for_box(box: int) -> int:
    """Days until next review for a given box (clamped to the valid range)."""
    box = max(1, min(box, MAX_BOX))
    return INTERVALS_DAYS[box]


def is_due(card: Flashcard, today: date | None = None) -> bool:
    """A card is due if it is new (due_at is None) or its due date has arrived."""
    if card.due_at is None:
        return True
    return date.fromisoformat(card.due_at) <= _today(today)


def due_cards(deck: Deck, today: date | None = None) -> list[Flashcard]:
    """Cards that should be studied today, lowest box first (most urgent)."""
    due = [c for c in deck.cards if is_due(card=c, today=today)]
    return sorted(due, key=lambda c: (c.box, c.due_at or ""))


def review(card: Flashcard, correct: bool, today: date | None = None) -> Flashcard:
    """Apply a review result to a card in place and reschedule it.

    Correct -> promote one box (capped at MAX_BOX). Wrong -> reset to box 1.
    The next due date is set from the resulting box's interval.
    """
    now = _today(today)
    card.reviews += 1
    if correct:
        card.correct += 1
        card.box = min(card.box + 1, MAX_BOX)
    else:
        card.box = 1
    card.due_at = (now + timedelta(days=interval_for_box(card.box))).isoformat()
    return card


def deck_stats(deck: Deck, today: date | None = None) -> dict:
    """Summary counts for display: total, due, and per-box distribution."""
    boxes = {b: 0 for b in INTERVALS_DAYS}
    for c in deck.cards:
        boxes[max(1, min(c.box, MAX_BOX))] += 1
    return {
        "total": len(deck.cards),
        "due": len(due_cards(deck, today=today)),
        "by_box": boxes,
    }
