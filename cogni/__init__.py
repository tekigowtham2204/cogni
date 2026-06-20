"""Cogni — turn study notes into spaced-repetition flashcards.

Public API:
    from cogni import generate_cards, Deck, Flashcard
    cards = generate_cards(notes_text)            # offline heuristic generator
    cards = generate_cards(notes_text, generator="claude")  # Claude-powered
"""
from .models import Flashcard, Deck
from .core import generate_cards, get_generator

__all__ = ["generate_cards", "get_generator", "Flashcard", "Deck"]
__version__ = "0.1.0"
