"""Tests for storage, the quiz session loop, and the CLI."""
import json
from datetime import date

from cogni import generate_cards
from cogni.cli import main
from cogni.models import Deck, Flashcard
from cogni.quiz import run_quiz
from cogni.storage import export_anki_tsv, load_deck, save_deck

TODAY = date(2026, 6, 20)


def test_deck_roundtrips_to_disk(tmp_path):
    deck = Deck(name="T", cards=generate_cards("Osmosis is the movement of water."))
    path = tmp_path / "d.json"
    save_deck(deck, path)
    restored = load_deck(path)
    assert restored.name == "T"
    assert restored.to_dict() == deck.to_dict()


def test_anki_export_escapes_tabs(tmp_path):
    deck = Deck(cards=[Flashcard(question="q\twith tab", answer="a\nwith nl")])
    out = tmp_path / "d.tsv"
    n = export_anki_tsv(deck, out)
    assert n == 1
    line = out.read_text(encoding="utf-8").strip()
    assert line.count("\t") == 1  # only the field separator
    assert "\n" not in line


def test_deck_add_dedupes():
    deck = Deck()
    assert deck.add(Flashcard(question="q", answer="a")) is True
    assert deck.add(Flashcard(question="q", answer="a")) is False
    assert len(deck) == 1


def _scripted_ask(responses):
    it = iter(responses)
    return lambda prompt="": next(it)


def test_run_quiz_grades_and_reschedules():
    deck = Deck(cards=[
        Flashcard(question="q1", answer="a1"),
        Flashcard(question="q2", answer="a2"),
    ])
    # For each card: (answer attempt, grade). First correct, second wrong.
    ask = _scripted_ask(["", "y", "", "n"])
    stats = run_quiz(deck, today=TODAY, ask=ask, show=lambda *_: None)
    assert stats["reviewed"] == 2
    assert stats["correct"] == 1
    # Correct card promoted to box 2; wrong card stays in box 1.
    boxes = sorted(c.box for c in deck.cards)
    assert boxes == [1, 2]
    # Both now have a scheduled due date.
    assert all(c.due_at is not None for c in deck.cards)


def test_run_quiz_blank_grade_counts_wrong():
    deck = Deck(cards=[Flashcard(question="q", answer="a", box=3)])
    ask = _scripted_ask(["", ""])  # reveal, then blank grade
    run_quiz(deck, today=TODAY, ask=ask, show=lambda *_: None)
    assert deck.cards[0].box == 1


def test_cli_generate_then_stats(tmp_path, capsys):
    notes = tmp_path / "notes.txt"
    notes.write_text("Mitochondria: the powerhouse of the cell.", encoding="utf-8")
    deck = tmp_path / "deck.json"

    rc = main(["generate", str(notes), "-d", str(deck), "-n", "Bio"])
    assert rc == 0
    assert "Generated 1 cards" in capsys.readouterr().out

    rc = main(["stats", "-d", str(deck)])
    out = capsys.readouterr().out
    assert rc == 0
    assert "Total cards: 1" in out


def test_cli_export(tmp_path, capsys):
    deck = Deck(cards=generate_cards("Osmosis is the movement of water."))
    deck_path = tmp_path / "deck.json"
    save_deck(deck, deck_path)
    out = tmp_path / "out.tsv"
    rc = main(["export", "-d", str(deck_path), "-o", str(out)])
    assert rc == 0
    assert out.exists()


def test_cli_generate_empty_input_errors(monkeypatch, capsys):
    import io

    monkeypatch.setattr("sys.stdin", io.StringIO("   "))
    rc = main(["generate"])
    assert rc == 2
    assert "no input" in capsys.readouterr().err
