import os

# Minimal card metadata dictionary for cards in the sample deck.
# Each entry contains the basic fields needed for evaluation.
# This structure is intentionally simple and can be replaced with an external API/DB later.
CARD_METADATA = {
    "Forest": {
        "is_land": True,
        "colors": ["G"],          # Colors of mana produced by this land
        "mana_value": 0,
        "card_type": "Land"
    },
    "Mountain": {
        "is_land": True,
        "colors": ["R"],          # Colors of mana produced by this land
        "mana_value": 0,
        "card_type": "Land"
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

def get_card_metadata(card_name: str) -> dict:
    """
    Retrieves metadata for a given card name.
    If the card is unknown, returns a generic fallback metadata dictionary.
    Guarantees safe default values for all curve support and mana smoothing fields.
    """
    # Normalize card name to handle minor casing or spacing differences
    normalized_name = card_name.strip()
    
    # Try case-insensitive matching if exact match fails
    meta = None
    if normalized_name in CARD_METADATA:
        meta = CARD_METADATA[normalized_name]
    else:
        for known_name in CARD_METADATA:
            if known_name.lower() == normalized_name.lower():
                meta = CARD_METADATA[known_name]
                break
        
    if meta is None:
        # Fallback for unknown cards
        meta = {
            "is_land": False,
            "colors": [],
            "mana_value": 0,
            "card_type": "Unknown"
        }
        
    # Build complete metadata with default values for curve support fields
    return {
        "is_land": meta.get("is_land", False),
        "colors": meta.get("colors", []),
        "mana_value": meta.get("mana_value", 0),
        "card_type": meta.get("card_type", "Unknown"),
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

def parse_decklist(file_path: str) -> list:
    """
    Reads a decklist text file where each line has the format:
    [Quantity] [Card Name]
    Returns a flat list of card names matching the total quantities.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Decklist file not found at: {file_path}")
        
    deck = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line or line.startswith("#"):
                continue  # Skip empty lines or comments
                
            parts = line.split(" ", 1)
            if len(parts) < 2:
                # Could be a card name with quantity 1 implied
                qty = 1
                card_name = parts[0]
            else:
                qty_str, card_name = parts
                try:
                    qty = int(qty_str)
                except ValueError:
                    # If the first token isn't a number, assume it's part of the card name with quantity 1
                    qty = 1
                    card_name = line
                    
            for _ in range(qty):
                deck.append(card_name.strip())
                
    return deck
