"""Tests for the Leitner scheduler — the deterministic heart of Cogni."""
from datetime import date

from cogni.models import Deck, Flashcard
from cogni.scheduler import (
    INTERVALS_DAYS,
    MAX_BOX,
    deck_stats,
    due_cards,
    interval_for_box,
    is_due,
    review,
)

TODAY = date(2026, 6, 20)


def test_interval_for_box_clamps():
    assert interval_for_box(1) == 1
    assert interval_for_box(MAX_BOX) == INTERVALS_DAYS[MAX_BOX]
    assert interval_for_box(99) == INTERVALS_DAYS[MAX_BOX]
    assert interval_for_box(0) == INTERVALS_DAYS[1]


def test_new_card_is_due():
    c = Flashcard(question="q", answer="a")  # due_at None
    assert is_due(c, TODAY)


def test_correct_answer_promotes_and_reschedules():
    c = Flashcard(question="q", answer="a", box=2)
    review(c, correct=True, today=TODAY)
    assert c.box == 3
    # box 3 interval is 4 days
    assert c.due_at == date(2026, 6, 24).isoformat()
    assert c.reviews == 1 and c.correct == 1


def test_wrong_answer_resets_to_box_one():
    c = Flashcard(question="q", answer="a", box=4)
    review(c, correct=False, today=TODAY)
    assert c.box == 1
    assert c.due_at == date(2026, 6, 21).isoformat()  # box 1 = +1 day
    assert c.reviews == 1 and c.correct == 0


def test_promotion_caps_at_max_box():
    c = Flashcard(question="q", answer="a", box=MAX_BOX)
    review(c, correct=True, today=TODAY)
    assert c.box == MAX_BOX


def test_card_not_due_until_due_date():
    c = Flashcard(question="q", answer="a", box=1)
    review(c, correct=True, today=TODAY)  # now due in 2 days (box 2)
    assert not is_due(c, TODAY)
    assert not is_due(c, date(2026, 6, 21))
    assert is_due(c, date(2026, 6, 22))


def test_due_cards_sorted_by_box_then_date():
    deck = Deck(cards=[
        Flashcard(question="late", answer="a", box=3, due_at="2026-06-19"),
        Flashcard(question="new", answer="a"),  # box 1, due now
        Flashcard(question="future", answer="a", box=1, due_at="2026-07-01"),
    ])
    due = due_cards(deck, TODAY)
    questions = [c.question for c in due]
    assert "future" not in questions  # not yet due
    assert questions[0] == "new"      # box 1 first


def test_deck_stats_counts_boxes_and_due():
    deck = Deck(cards=[
        Flashcard(question="a", answer="x"),               # box 1, due
        Flashcard(question="b", answer="y", box=2, due_at="2026-07-01"),  # not due
        Flashcard(question="c", answer="z", box=5, due_at="2026-06-01"),  # due
    ])
    s = deck_stats(deck, TODAY)
    assert s["total"] == 3
    assert s["due"] == 2
    assert s["by_box"][1] == 1 and s["by_box"][2] == 1 and s["by_box"][5] == 1
