"""Top-level orchestration for card generation."""
from __future__ import annotations

from .generator import ClaudeGenerator, Generator, HeuristicGenerator
from .models import Flashcard

_GENERATORS = {
    "heuristic": HeuristicGenerator,
    "claude": ClaudeGenerator,
}


def get_generator(name: str = "heuristic", **kwargs) -> Generator:
    """Return a generator instance by name ('heuristic' or 'claude')."""
    try:
        factory = _GENERATORS[name]
    except KeyError:
        raise ValueError(
            f"Unknown generator {name!r}. Available: {', '.join(sorted(_GENERATORS))}."
        )
    return factory(**kwargs)


def generate_cards(
    text: str, generator: str | Generator = "heuristic", **kwargs
) -> list[Flashcard]:
    """Generate flashcards from study notes.

    Args:
        text: Raw study notes.
        generator: Generator name ('heuristic' default, or 'claude') or instance.
        **kwargs: Passed to the generator constructor when ``generator`` is a name.
    """
    if not isinstance(text, str):
        raise TypeError("text must be a string")
    gen = generator if not isinstance(generator, str) else get_generator(generator, **kwargs)
    return gen.generate(text)
