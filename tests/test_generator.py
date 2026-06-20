"""Tests for the offline heuristic generator and the Claude wiring."""
import json

from cogni import generate_cards
from cogni.generator import ClaudeGenerator, HeuristicGenerator

NOTES = """\
Photosynthesis: the process by which plants convert light into chemical energy.
Mitochondria - the powerhouse of the cell.
Osmosis is the movement of water across a semipermeable membrane.
The capital of France is Paris.
This line has no extractable structure at all and should be skipped today.
"""


def test_definition_lines_become_cards():
    cards = generate_cards(NOTES)
    qs = {c.question for c in cards}
    assert "What is Photosynthesis?" in qs
    assert "What is Mitochondria?" in qs


def test_title_like_lines_are_skipped():
    # "Topic — study notes" is a heading, not a definition (2-word RHS).
    cards = generate_cards("Cell Biology — study notes")
    assert cards == []


def test_is_a_sentences_become_cards():
    cards = generate_cards(NOTES)
    answers = " ".join(c.answer for c in cards).lower()
    assert "movement of water" in answers


def test_generation_is_deterministic_and_deduped():
    a = [c.to_dict() for c in HeuristicGenerator().generate(NOTES)]
    b = [c.to_dict() for c in HeuristicGenerator().generate(NOTES)]
    assert a == b
    ids = [c["id"] for c in a]
    assert len(ids) == len(set(ids))  # no duplicate cards


def test_every_card_starts_in_box_one_and_new():
    for c in generate_cards(NOTES):
        assert c.box == 1
        assert c.due_at is None


def test_generate_cards_rejects_non_string():
    import pytest

    with pytest.raises(TypeError):
        generate_cards(42)  # type: ignore[arg-type]


# --- Claude generator with a fake client (offline) ---------------------------


class _Block:
    type = "text"

    def __init__(self, text):
        self.text = text


class _Resp:
    def __init__(self, payload):
        self.content = [_Block(payload)]


class _Messages:
    def __init__(self, payload):
        self._payload = payload
        self.last_kwargs = None

    def create(self, **kwargs):
        self.last_kwargs = kwargs
        return _Resp(self._payload)


class _Client:
    def __init__(self, payload):
        self.messages = _Messages(payload)


def test_claude_generator_parses_cards():
    payload = json.dumps(
        {"cards": [{"question": "Why does X?", "answer": "Because Y."}]}
    )
    gen = ClaudeGenerator(client=_Client(payload), model="claude-opus-4-8")
    cards = gen.generate("notes")
    assert len(cards) == 1
    assert cards[0].question == "Why does X?"
    assert gen._client.messages.last_kwargs["model"] == "claude-opus-4-8"
