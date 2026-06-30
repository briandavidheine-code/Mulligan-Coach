"""Thin WS1 bridge to the existing Mulligan Coach CLI."""

from pathlib import Path
import re
import sys


REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from main import main as run_mulligan_coach


def normalize_hand_prefix(hand_input: str) -> str:
    """Accept full play/draw words while preserving the engine's p/d input path."""
    match = re.match(r"^\s*(play|draw)(?=\s|:)(.*)$", hand_input, flags=re.IGNORECASE)
    if not match:
        return hand_input

    prefix = "p" if match.group(1).lower() == "play" else "d"
    rest = match.group(2).lstrip()
    if rest.startswith(":"):
        rest = rest[1:].lstrip()
    return f"{prefix} {rest}"


def normalize_argv(argv: list) -> list:
    normalized = list(argv)
    for index, arg in enumerate(normalized):
        if arg == "--hand" and index + 1 < len(normalized):
            normalized[index + 1] = normalize_hand_prefix(normalized[index + 1])
        elif arg.startswith("--hand="):
            key, value = arg.split("=", 1)
            normalized[index] = f"{key}={normalize_hand_prefix(value)}"
    return normalized


if __name__ == "__main__":
    run_mulligan_coach(normalize_argv(sys.argv[1:]))
