"""Command-line interface for Cogni: generate, quiz, stats, export."""
from __future__ import annotations

import argparse
import sys

from . import __version__
from .core import generate_cards
from .models import Deck
from .quiz import run_quiz
from .scheduler import deck_stats
from .storage import export_anki_tsv, load_deck, save_deck


def _read_text(path: str | None) -> str:
    if path:
        with open(path, "r", encoding="utf-8") as fh:
            return fh.read()
    return sys.stdin.read()


def cmd_generate(args) -> int:
    text = _read_text(args.input)
    if not text.strip():
        print("error: no input text provided", file=sys.stderr)
        return 2
    kwargs = {"model": args.model} if args.generator == "claude" else {}
    try:
        cards = generate_cards(text, generator=args.generator, **kwargs)
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    deck = Deck(name=args.name)
    added = deck.extend(cards)
    save_deck(deck, args.deck)
    print(f"Generated {added} cards -> {args.deck}")
    return 0


def cmd_quiz(args) -> int:
    try:
        deck = load_deck(args.deck)
    except OSError as exc:
        print(f"error: could not open deck {args.deck}: {exc}", file=sys.stderr)
        return 2
    stats = run_quiz(deck, limit=args.limit)
    save_deck(deck, args.deck)
    if stats["reviewed"] == 0:
        print("Nothing due right now. Come back later!")
    else:
        print(
            f"\nReviewed {stats['reviewed']} — "
            f"{stats['correct']} correct. {stats['remaining_due']} still due."
        )
    return 0


def cmd_stats(args) -> int:
    try:
        deck = load_deck(args.deck)
    except OSError as exc:
        print(f"error: could not open deck {args.deck}: {exc}", file=sys.stderr)
        return 2
    s = deck_stats(deck)
    print(f"Deck: {deck.name}")
    print(f"Total cards: {s['total']}    Due now: {s['due']}")
    print("By Leitner box: " + ", ".join(f"box {b}={n}" for b, n in s["by_box"].items()))
    return 0


def cmd_export(args) -> int:
    try:
        deck = load_deck(args.deck)
    except OSError as exc:
        print(f"error: could not open deck {args.deck}: {exc}", file=sys.stderr)
        return 2
    n = export_anki_tsv(deck, args.out)
    print(f"Exported {n} cards -> {args.out} (import into Anki as tab-separated)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="cogni", description="Spaced-repetition study from your notes.")
    p.add_argument("--version", action="version", version=f"cogni {__version__}")
    sub = p.add_subparsers(dest="command", required=True)

    g = sub.add_parser("generate", help="Generate a deck from notes.")
    g.add_argument("input", nargs="?", help="Notes file (stdin if omitted).")
    g.add_argument("-d", "--deck", default="deck.json", help="Output deck path.")
    g.add_argument("-n", "--name", default="My Deck", help="Deck name.")
    g.add_argument("-g", "--generator", default="heuristic", choices=["heuristic", "claude"])
    g.add_argument("--model", default="claude-opus-4-8", help="Model id for the Claude generator.")
    g.set_defaults(func=cmd_generate)

    q = sub.add_parser("quiz", help="Study the cards that are due.")
    q.add_argument("-d", "--deck", default="deck.json")
    q.add_argument("--limit", type=int, default=None, help="Max cards this session.")
    q.set_defaults(func=cmd_quiz)

    s = sub.add_parser("stats", help="Show deck progress.")
    s.add_argument("-d", "--deck", default="deck.json")
    s.set_defaults(func=cmd_stats)

    e = sub.add_parser("export", help="Export to Anki-compatible TSV.")
    e.add_argument("-d", "--deck", default="deck.json")
    e.add_argument("-o", "--out", default="deck.tsv")
    e.set_defaults(func=cmd_export)
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    return args.func(args)


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
