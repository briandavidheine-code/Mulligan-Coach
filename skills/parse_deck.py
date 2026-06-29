import json
import os
import re
from pathlib import Path

# Minimal card metadata dictionary for cards in the sample deck.
# Each entry contains the basic fields needed for evaluation.
# This structure is intentionally simple and can be replaced with an external API/DB later.
CARD_METADATA = {
    "Plains": {
        "is_land": True,
        "colors": ["W"],
        "mana_value": 0,
        "card_type": "Land",
        "display_cost": "Land"
    },
    "Island": {
        "is_land": True,
        "colors": ["U"],
        "mana_value": 0,
        "card_type": "Land",
        "display_cost": "Land"
    },
    "Swamp": {
        "is_land": True,
        "colors": ["B"],
        "mana_value": 0,
        "card_type": "Land",
        "display_cost": "Land"
    },
    "Mountain": {
        "is_land": True,
        "colors": ["R"],          # Colors of mana produced by this land
        "mana_value": 0,
        "card_type": "Land",
        "display_cost": "Land"
    },
    "Forest": {
        "is_land": True,
        "colors": ["G"],          # Colors of mana produced by this land
        "mana_value": 0,
        "card_type": "Land",
        "display_cost": "Land"
    },
    "Llanowar Elves": {
        "is_land": False,
        "colors": ["G"],
        "color_requirements": {"G": 1},
        "mana_value": 1,
        "card_type": "Creature",
        "produces_mana": True
    },
    "Giant Growth": {
        "is_land": False,
        "colors": ["G"],
        "color_requirements": {"G": 1},
        "mana_value": 1,
        "card_type": "Instant",
        "is_combat_trick": True
    },
    "Shock": {
        "is_land": False,
        "colors": ["R"],
        "color_requirements": {"R": 1},
        "mana_value": 1,
        "card_type": "Instant",
        "is_removal": True
    },
    "Goblin Piker": {
        "is_land": False,
        "colors": ["R"],
        "color_requirements": {"R": 1},
        "mana_value": 2,
        "card_type": "Creature"
    },
    "Centaur Courser": {
        "is_land": False,
        "colors": ["G"],
        "color_requirements": {"G": 1},
        "mana_value": 3,
        "card_type": "Creature"
    },
    "Volcanic Dragon": {
        "is_land": False,
        "colors": ["R"],
        "color_requirements": {"R": 2},
        "mana_value": 6,
        "card_type": "Creature"
    },
    "Colossal Dreadmaw": {
        "is_land": False,
        "colors": ["G"],
        "color_requirements": {"G": 2},
        "mana_value": 6,
        "card_type": "Creature"
    },
    "Divination": {
        "is_land": False,
        "colors": ["U"],
        "mana_value": 3,
        "card_type": "Sorcery",
        "draws_cards": 2
    },
    "Elvish Visionary": {
        "is_land": False,
        "colors": ["G"],
        "mana_value": 2,
        "card_type": "Creature",
        "draws_cards": 1
    },
    "Landcycler Spell": {
        "is_land": False,
        "colors": ["W"],
        "mana_value": 6,
        "card_type": "Creature",
        "finds_land": True,
        "landcycling_cost": 2
    },
    "Scry Spell": {
        "is_land": False,
        "colors": ["U"],
        "mana_value": 1,
        "card_type": "Instant",
        "filters_cards": 2
    },
    "Land Search Spell": {
        "is_land": False,
        "colors": ["G"],
        "mana_value": 2,
        "card_type": "Sorcery",
        "finds_land": True
    }
}

BASIC_LANDS = {
    "plains": "Plains",
    "island": "Island",
    "swamp": "Swamp",
    "mountain": "Mountain",
    "forest": "Forest",
}
REAL_METADATA_PATHS = [
    Path("data/tagged_cards.json"),
    Path("data/combined_cards.json"),
]
REAL_CARD_METADATA = None
ARENA_SUFFIX_RE = re.compile(r"\s+\([A-Za-z0-9]+\)\s+\S+\s*$")


class UnknownCardMetadataError(ValueError):
    """Raised when a deck file contains a card missing from known metadata."""


def normalize_card_name(card_name: str) -> str:
    return " ".join(card_name.strip().split()).lower()


def strip_arena_suffix(card_name: str) -> str:
    return ARENA_SUFFIX_RE.sub("", card_name).strip()


def _parse_color_requirements_from_mana_cost(mana_cost: str, colors: list) -> dict:
    if not mana_cost:
        return {c: 1 for c in colors}

    requirements = {}
    for symbol in re.findall(r"\{([^}]+)\}", mana_cost):
        for color in "WUBRG":
            if color in symbol:
                requirements[color] = requirements.get(color, 0) + 1
    return requirements or {c: 1 for c in colors}




def _metadata_from_real_card(card: dict) -> dict:
    colors = card.get("colors") or []
    mana_cost = card.get("mana_cost") or ""
    type_line = card.get("type_line") or card.get("card_type") or "Unknown"
    is_land = bool(card.get("is_land")) or "land" in type_line.lower()
    display_cost = card.get("display_cost") or ("Land" if is_land else "0")

    return {
        "is_land": is_land,
        "colors": colors,
        "color_requirements": _parse_color_requirements_from_mana_cost(mana_cost, colors),
        "mana_value": int(card.get("mana_value") or 0),
        "card_type": type_line,
        "display_cost": display_cost,
        "role_tags": card.get("role_tags", []),
        "role_details": card.get("role_details", {}),
    }


def load_real_card_metadata() -> dict:
    global REAL_CARD_METADATA
    if REAL_CARD_METADATA is not None:
        return REAL_CARD_METADATA

    metadata = {}
    for path in REAL_METADATA_PATHS:
        if not path.exists():
            continue
        with open(path, encoding="utf-8") as json_file:
            for card in json.load(json_file):
                name = card.get("name")
                if name:
                    metadata[normalize_card_name(name)] = (name, _metadata_from_real_card(card))
        break

    REAL_CARD_METADATA = metadata
    return REAL_CARD_METADATA


def find_known_card_name(card_name: str):
    cleaned = strip_arena_suffix(card_name)
    normalized = normalize_card_name(cleaned)

    if normalized in BASIC_LANDS:
        return BASIC_LANDS[normalized]

    for known_name in CARD_METADATA:
        if normalize_card_name(known_name) == normalized:
            return known_name

    real_metadata = load_real_card_metadata()
    if normalized in real_metadata:
        return real_metadata[normalized][0]

    return None


def validate_card_known(card_name: str) -> str:
    known_name = find_known_card_name(card_name)
    if known_name is None:
        raise UnknownCardMetadataError(
            f"Missing card metadata for '{card_name}'. Check the card name or update data/combined_cards.json."
        )
    return known_name


def get_card_metadata(card_name: str) -> dict:
    """
    Retrieves metadata for a given card name.
    If the card is unknown, returns a generic fallback metadata dictionary.
    Guarantees safe default values for all curve support and mana smoothing fields.
    """
    normalized_name = card_name.strip()

    meta = None
    if normalized_name in CARD_METADATA:
        meta = CARD_METADATA[normalized_name]
    else:
        for known_name in CARD_METADATA:
            if known_name.lower() == normalized_name.lower():
                meta = CARD_METADATA[known_name]
                break

    if meta is None:
        real_metadata = load_real_card_metadata()
        real_match = real_metadata.get(normalize_card_name(normalized_name))
        if real_match:
            _, meta = real_match

    if meta is None:
        meta = {
            "is_land": False,
            "colors": [],
            "mana_value": 0,
            "card_type": "Unknown"
        }

    return {
        "is_land": meta.get("is_land", False),
        "colors": meta.get("colors", []),
        "mana_value": int(meta.get("mana_value", 0)),
        "card_type": meta.get("card_type", "Unknown"),
        "display_cost": meta.get("display_cost"),
        "role_tags": meta.get("role_tags", []),
        "role_details": meta.get("role_details", {}),
        "produces_mana": meta.get("produces_mana", False),
        "finds_land": meta.get("finds_land", False),
        "draws_cards": int(meta.get("draws_cards", 0)),
        "filters_cards": int(meta.get("filters_cards", 0)),
        "landcycling_cost": int(meta.get("landcycling_cost", 0)),
        "creates_treasure": meta.get("creates_treasure", False),
        "is_combat_trick": meta.get("is_combat_trick", False),
        "is_removal": meta.get("is_removal", False),
        "color_requirements": meta.get("color_requirements", {c: 1 for c in meta.get("colors", [])})
    }


def _line_is_counted_card(line: str) -> bool:
    return bool(re.match(r"^\d+\s+\S", line))


def parse_decklist(file_path: str) -> list:
    """
    Reads a simple or Arena-export decklist file and returns a flat list of card names.
    If a Deck section exists, only cards in that section are loaded; Sideboard is ignored.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Decklist file not found at: {file_path}")

    with open(file_path, "r", encoding="utf-8") as f:
        raw_lines = [line.strip() for line in f]

    has_deck_section = any(line.lower() == "deck" for line in raw_lines)
    in_deck_section = not has_deck_section
    deck = []

    for line in raw_lines:
        if not line or line.startswith("#"):
            continue

        lowered = line.lower()
        if lowered == "deck":
            in_deck_section = True
            continue
        if lowered == "sideboard":
            in_deck_section = False
            continue
        if has_deck_section and not in_deck_section:
            continue
        if not _line_is_counted_card(line):
            continue

        qty_str, card_name = line.split(" ", 1)
        qty = int(qty_str)
        cleaned_name = strip_arena_suffix(card_name)
        known_name = validate_card_known(cleaned_name)
        deck.extend([known_name] * qty)

    return deck
