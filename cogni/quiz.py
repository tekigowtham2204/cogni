"""Interactive study session logic, decoupled from real I/O for testability."""
from __future__ import annotations

from datetime import date
from typing import Callable

from .models import Deck
from .scheduler import due_cards, review

AskFn = Callable[[str], str]
ShowFn = Callable[[str], None]


def run_quiz(
    deck: Deck,
    today: date | None = None,
    ask: AskFn = input,
    show: ShowFn = print,
    limit: int | None = None,
) -> dict:
    """Run a spaced-repetition session over the due cards in ``deck``.

    For each due card the user is shown the question, prompted for their answer,
    shown the real answer, then asked whether they got it right. The card is
    rescheduled via the Leitner scheduler. Mutates ``deck`` in place.

    ``ask`` and ``show`` are injectable so the session can be driven by tests or
    any front-end. Returns a stats dict: reviewed / correct counts.

    A blank answer to the grade prompt counts as incorrect (safe default).
    """
    queue = due_cards(deck, today=today)
    if limit is not None:
        queue = queue[:limit]

    reviewed = 0
    correct = 0
    for i, card in enumerate(queue, start=1):
        show(f"\nCard {i}/{len(queue)} — {card.question}")
        ask("Your answer (press Enter to reveal): ")
        show(f"Answer: {card.answer}")
        verdict = ask("Did you get it right? [y/N]: ").strip().lower()
        ok = verdict in ("y", "yes")
        review(card, correct=ok, today=today)
        reviewed += 1
        correct += int(ok)

    return {"reviewed": reviewed, "correct": correct, "remaining_due": len(due_cards(deck, today=today))}
