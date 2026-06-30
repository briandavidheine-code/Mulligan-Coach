import argparse
import sys
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

import main as coach_cli


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Evaluate an MTG Limited opening hand through the Mulligan Coach engine."
    )
    parser.add_argument("--deck-file", required=True, help="Path to a simple or Arena-export decklist file.")
    parser.add_argument(
        "--hand",
        required=True,
        help='Seven-card hand as card names or deck numbers. May start with play/draw prefix, e.g. "p 1, 2, 3, 4, 5, 8, 12".',
    )
    parser.add_argument("--verbose", action="store_true", help="Print the full detailed hand math report.")
    return parser.parse_args(argv)


def normalize_hand_prefix(hand: str) -> str:
    stripped = hand.strip()
    lowered = stripped.lower()
    for word, prefix in [("play", "p"), ("draw", "d")]:
        if lowered == word:
            return prefix
        if lowered.startswith(f"{word} "):
            return f"{prefix} {stripped[len(word):].lstrip()}"
        if lowered.startswith(f"{word}:"):
            return f"{prefix}: {stripped[len(word) + 1:].lstrip()}"
    return hand

def main(argv=None):
    args = parse_args(argv)
    coach_args = ["--deck-file", args.deck_file, "--hand", normalize_hand_prefix(args.hand)]
    if args.verbose:
        coach_args.append("--verbose")
    coach_cli.main(coach_args)


if __name__ == "__main__":
    main()

