"""Pluggable flashcard generators.

`HeuristicGenerator` is fully offline and deterministic. `ClaudeGenerator` calls
the Anthropic API for richer, more natural question/answer pairs.
"""
from __future__ import annotations

import re
from typing import Protocol

from .models import Flashcard

# "Term: definition", "Term - definition", "Term — definition"
_DEF_LINE = re.compile(r"^\s*(?:[-*]\s*)?(?P<term>[^:\-—]{2,60}?)\s*[:\-—]\s+(?P<defn>.+\S)\s*$")
# "<subject> is/are/means/refers to <rest>"
_IS_A = re.compile(
    r"^\s*(?P<subject>.{3,60}?)\s+(?P<verb>is|are|was|were|means|refers to|is defined as)\s+(?P<rest>.+\S)\s*$",
    re.IGNORECASE,
)
_SENTENCE_SPLIT = re.compile(r"(?<=[.!?])\s+")


def _looks_like_term(text: str) -> bool:
    # A term is short and not a full sentence.
    return 0 < len(text.split()) <= 6 and not text.endswith((".", "?", "!"))


class Generator(Protocol):
    name: str

    def generate(self, text: str) -> list[Flashcard]:  # pragma: no cover - interface
        ...


class HeuristicGenerator:
    """Deterministic Q/A extraction from study notes. Always available offline."""

    name = "heuristic"

    def generate(self, text: str) -> list[Flashcard]:
        cards: list[Flashcard] = []
        seen: set[str] = set()

        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line:
                continue

            m = _DEF_LINE.match(line)
            if m and _looks_like_term(m.group("term")):
                term = m.group("term").strip()
                defn = m.group("defn").strip()
                # Guard against title/heading lines ("Topic — study notes"):
                # a real definition is a phrase, not a two-word label.
                if len(defn.split()) >= 3 or defn.endswith("."):
                    self._push(cards, seen, f"What is {term}?", defn)
                continue

            # Fall back to sentence-level "X is Y" patterns within the line.
            for sentence in _SENTENCE_SPLIT.split(line):
                sm = _IS_A.match(sentence.strip())
                if sm and _looks_like_term(sm.group("subject")):
                    subj = sm.group("subject").strip()
                    answer = sentence.strip().rstrip(".")
                    self._push(cards, seen, f"What {sm.group('verb').lower()} {subj}?", answer)

        return cards

    @staticmethod
    def _push(cards, seen, question, answer):
        key = question.lower()
        if key in seen or not answer:
            return
        seen.add(key)
        cards.append(Flashcard(question=question, answer=answer))


_SYSTEM_PROMPT = (
    "You are an expert tutor who creates high-quality spaced-repetition "
    "flashcards from study material. Produce clear, atomic question/answer "
    "pairs that test understanding, not trivia. Each answer must be supported by "
    "the source text. Prefer 'why' and 'how' questions where the material allows."
)

_OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "cards": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "question": {"type": "string"},
                    "answer": {"type": "string"},
                },
                "required": ["question", "answer"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["cards"],
    "additionalProperties": False,
}


class ClaudeGenerator:
    """Anthropic-powered flashcard generation. Requires `anthropic` + a key."""

    name = "claude"

    def __init__(self, model: str = "claude-opus-4-8", client=None, max_tokens: int = 4096):
        self.model = model
        self.max_tokens = max_tokens
        self._client = client

    def _get_client(self):
        if self._client is not None:
            return self._client
        try:
            import anthropic
        except ImportError as exc:  # pragma: no cover - message-only path
            raise RuntimeError(
                "The 'anthropic' package is required for the Claude generator. "
                "Install it with `pip install anthropic`, or use generator='heuristic'."
            ) from exc
        self._client = anthropic.Anthropic()
        return self._client

    def generate(self, text: str) -> list[Flashcard]:
        import json

        client = self._get_client()
        response = client.messages.create(
            model=self.model,
            max_tokens=self.max_tokens,
            system=_SYSTEM_PROMPT,
            output_config={"format": {"type": "json_schema", "schema": _OUTPUT_SCHEMA}},
            messages=[
                {
                    "role": "user",
                    "content": "Create flashcards from these notes:\n\n" + text,
                }
            ],
        )
        payload = next(b.text for b in response.content if b.type == "text")
        data = json.loads(payload)
        return [
            Flashcard(question=c["question"], answer=c["answer"])
            for c in data.get("cards", [])
            if c.get("question") and c.get("answer")
        ]
