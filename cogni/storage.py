"""Deck persistence (native JSON) and Anki-compatible TSV export."""
from __future__ import annotations

import json
from pathlib import Path

from .models import Deck


def save_deck(deck: Deck, path: str | Path) -> None:
    Path(path).write_text(deck.to_json(), encoding="utf-8")


def load_deck(path: str | Path) -> Deck:
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    return Deck.from_dict(data)


def export_anki_tsv(deck: Deck, path: str | Path) -> int:
    """Write a tab-separated question<TAB>answer file importable by Anki.

    Returns the number of cards written. Tabs/newlines in fields are escaped so
    each card stays on one line.
    """
    lines = []
    for c in deck.cards:
        q = c.question.replace("\t", " ").replace("\n", " ")
        a = c.answer.replace("\t", " ").replace("\n", " ")
        lines.append(f"{q}\t{a}")
    Path(path).write_text("\n".join(lines) + ("\n" if lines else ""), encoding="utf-8")
    return len(lines)
