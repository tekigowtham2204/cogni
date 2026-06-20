"""Data models: flashcards and decks."""
from __future__ import annotations

from dataclasses import dataclass, field, asdict
from typing import Optional, Iterable
import hashlib
import json


def _card_id(question: str, answer: str) -> str:
    h = hashlib.sha1(f"{question.strip()}|{answer.strip()}".encode("utf-8"))
    return h.hexdigest()[:12]


@dataclass
class Flashcard:
    """A single question/answer card with Leitner spaced-repetition state.

    Attributes:
        box: Leitner box number (1 = review soonest, higher = mastered).
        due_at: ISO date string the card next becomes due, or None for "new"
            (due immediately).
        reviews / correct: lifetime counters for simple stats.
    """

    question: str
    answer: str
    box: int = 1
    due_at: Optional[str] = None
    reviews: int = 0
    correct: int = 0
    id: str = ""

    def __post_init__(self):
        if not self.id:
            self.id = _card_id(self.question, self.answer)

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Flashcard":
        return cls(
            question=data["question"],
            answer=data["answer"],
            box=int(data.get("box", 1)),
            due_at=data.get("due_at"),
            reviews=int(data.get("reviews", 0)),
            correct=int(data.get("correct", 0)),
            id=data.get("id", ""),
        )


@dataclass
class Deck:
    """A named collection of flashcards."""

    name: str = "Untitled Deck"
    cards: list[Flashcard] = field(default_factory=list)

    def __len__(self) -> int:
        return len(self.cards)

    def add(self, card: Flashcard) -> bool:
        """Add a card unless one with the same id already exists. Returns added?"""
        if any(c.id == card.id for c in self.cards):
            return False
        self.cards.append(card)
        return True

    def extend(self, cards: Iterable[Flashcard]) -> int:
        return sum(1 for c in cards if self.add(c))

    def to_dict(self) -> dict:
        return {"name": self.name, "cards": [c.to_dict() for c in self.cards]}

    def to_json(self, indent: int = 2) -> str:
        return json.dumps(self.to_dict(), indent=indent, ensure_ascii=False)

    @classmethod
    def from_dict(cls, data: dict) -> "Deck":
        return cls(
            name=data.get("name", "Untitled Deck"),
            cards=[Flashcard.from_dict(c) for c in data.get("cards", [])],
        )
