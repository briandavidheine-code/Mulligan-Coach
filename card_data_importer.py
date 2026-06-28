import argparse
import csv
import json
import re
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

DEFAULT_STATS_PATH = Path("data/card_stats.csv")
DEFAULT_METADATA_PATH = Path("data/card_metadata.json")
DEFAULT_PROCESSED_CARDS_PATH = Path("data/processed_cards.json")
DEFAULT_OUTPUT_PATH = Path("data/combined_cards.json")
SCRYFALL_SEARCH_URL = "https://api.scryfall.com/cards/search"
MIN_GIH_SAMPLE_SIZE = 1000

INTEGER_FIELDS = {
    "# Seen",
    "# Picked",
    "# GP",
    "# OH",
    "# GD",
    "# GIH",
    "# GNS",
}

DECIMAL_FIELDS = {
    "ALSA",
    "ATA",
}

PERCENT_FIELDS = {
    "% GP",
    "GP WR",
    "OH WR",
    "GD WR",
    "GIH WR",
    "GNS WR",
}

POINT_FIELDS = {
    "IIH",
}

SCRYFALL_METADATA_FIELDS = [
    "name",
    "mana_cost",
    "cmc",
    "colors",
    "color_identity",
    "type_line",
    "oracle_text",
    "rarity",
    "set",
    "collector_number",
    "layout",
    "card_faces",
]


def normalize_card_name(name: str) -> str:
    """Normalize card names for joining local 17Lands and Scryfall-style data."""
    if name is None:
        return ""
    normalized = unicodedata.normalize("NFKD", str(name))
    normalized = "".join(char for char in normalized if not unicodedata.combining(char))
    normalized = normalized.casefold()
    normalized = re.sub(r"[^a-z0-9]+", " ", normalized)
    return " ".join(normalized.split())


def _get_field(row: dict, aliases: list):
    lookup = {str(key).casefold(): value for key, value in row.items()}
    for alias in aliases:
        value = lookup.get(alias.casefold())
        if value not in (None, ""):
            return value
    return None


def _blank_to_none(value):
    if value is None:
        return None
    if isinstance(value, str) and value.strip() == "":
        return None
    return value


def parse_int(value):
    value = _blank_to_none(value)
    if value is None:
        return None
    try:
        return int(str(value).replace(",", "").strip())
    except ValueError:
        return None


def parse_decimal(value):
    value = _blank_to_none(value)
    if value is None:
        return None
    try:
        return float(str(value).strip())
    except ValueError:
        return None


def parse_percent(value):
    value = _blank_to_none(value)
    if value is None:
        return None
    text = str(value).strip()
    if text.endswith("%"):
        text = text[:-1]
    return parse_decimal(text)


def parse_points(value):
    value = _blank_to_none(value)
    if value is None:
        return None
    text = str(value).strip()
    if text.casefold().endswith("pp"):
        text = text[:-2]
    return parse_decimal(text)


def parse_card_stat_row(row: dict) -> dict:
    parsed = {}
    for key, value in row.items():
        if key in INTEGER_FIELDS:
            parsed[key] = parse_int(value)
        elif key in DECIMAL_FIELDS:
            parsed[key] = parse_decimal(value)
        elif key in PERCENT_FIELDS:
            parsed[key] = parse_percent(value)
        elif key in POINT_FIELDS:
            parsed[key] = parse_points(value)
        else:
            parsed[key] = _blank_to_none(value)

    name = _get_field(parsed, ["name", "card_name", "card", "Name"])
    parsed["normalized_name"] = normalize_card_name(name)
    return parsed


def load_card_stats(path=DEFAULT_STATS_PATH) -> list:
    """Load a local 17Lands-style CSV with typed metric fields."""
    with open(path, newline="", encoding="utf-8-sig") as csv_file:
        return [parse_card_stat_row(row) for row in csv.DictReader(csv_file)]


def build_card_stats_summary(rows: list, min_gih=MIN_GIH_SAMPLE_SIZE, limit=10) -> dict:
    rows_with_gih_wr = [row for row in rows if row.get("GIH WR") is not None]
    sample_rows = [
        row for row in rows_with_gih_wr
        if row.get("# GIH") is not None and row["# GIH"] >= min_gih
    ]

    top_by_gih_wr = sorted(
        sample_rows,
        key=lambda row: (row["GIH WR"], row.get("Name") or ""),
        reverse=True,
    )
    bottom_by_gih_wr = sorted(
        sample_rows,
        key=lambda row: (row["GIH WR"], row.get("Name") or ""),
    )

    return {
        "total_rows": len(rows),
        "rows_with_gih_wr": len(rows_with_gih_wr),
        "rows_missing_gih_wr": len(rows) - len(rows_with_gih_wr),
        "rows_with_min_gih": len(sample_rows),
        "min_gih": min_gih,
        "top_cards": top_by_gih_wr[:limit],
        "bottom_cards": bottom_by_gih_wr[:limit],
    }


def _print_ranked_cards(cards: list) -> None:
    if not cards:
        print("No cards found")
        return

    for index, row in enumerate(cards, start=1):
        print(f"{index}. {row.get('Name')} - {row.get('GIH WR')}% GIH WR over {row.get('# GIH')} GIH")


def print_card_stats_summary(summary: dict) -> None:
    print(f"Loaded {summary['total_rows']} card stat rows")
    print(f"Rows with GIH WR: {summary['rows_with_gih_wr']}")
    print(f"Rows missing GIH WR: {summary['rows_missing_gih_wr']}")
    print(f"Rows with # GIH >= {summary['min_gih']}: {summary['rows_with_min_gih']}")
    print()
    print("GIH WR is the primary card-quality metric; # GIH is the sample-size filter.")
    print()
    print(f"Top cards by GIH WR (# GIH >= {summary['min_gih']}):")
    _print_ranked_cards(summary["top_cards"])
    print()
    print(f"Bottom cards by GIH WR (# GIH >= {summary['min_gih']}):")
    _print_ranked_cards(summary["bottom_cards"])


def summarize_card_stats(path=DEFAULT_STATS_PATH, min_gih=MIN_GIH_SAMPLE_SIZE, limit=10) -> dict:
    rows = load_card_stats(path)
    summary = build_card_stats_summary(rows, min_gih=min_gih, limit=limit)
    print_card_stats_summary(summary)
    return summary


def build_scryfall_search_url(set_code: str) -> str:
    query = urllib.parse.urlencode({
        "q": f"e:{set_code}",
        "unique": "prints",
        "order": "set",
    })
    return f"{SCRYFALL_SEARCH_URL}?{query}"


def fetch_json(url: str) -> dict:
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/json",
            "User-Agent": "mulligan-coach/0.1 local data importer",
        },
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))


def simplify_scryfall_card(card: dict) -> dict:
    return {
        field: card.get(field)
        for field in SCRYFALL_METADATA_FIELDS
        if field in card
    }


def fetch_scryfall_cards(set_code: str, fetch_page=fetch_json) -> list:
    cards = []
    url = build_scryfall_search_url(set_code)

    while url:
        page = fetch_page(url)
        cards.extend(simplify_scryfall_card(card) for card in page.get("data", []))
        url = page.get("next_page") if page.get("has_more") else None

    return cards


def build_scryfall_metadata_summary(cards: list, output_path=DEFAULT_METADATA_PATH) -> dict:
    return {
        "loaded_cards": len(cards),
        "output_path": str(output_path).replace("\\", "/"),
        "cards_with_mana_cost": sum(1 for card in cards if card.get("mana_cost")),
        "cards_with_card_faces": sum(1 for card in cards if card.get("card_faces")),
        "cards_missing_oracle_text": sum(1 for card in cards if not card.get("oracle_text")),
    }


def write_card_metadata(cards: list, path=DEFAULT_METADATA_PATH) -> None:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as json_file:
        json.dump(cards, json_file, indent=2, sort_keys=True)
        json_file.write("\n")


def print_scryfall_metadata_summary(summary: dict) -> None:
    print(f"Loaded {summary['loaded_cards']} Scryfall card objects")
    print(f"Wrote {summary['output_path']}")
    print(f"Cards with mana_cost: {summary['cards_with_mana_cost']}")
    print(f"Cards with card_faces: {summary['cards_with_card_faces']}")
    print(f"Cards with missing oracle_text: {summary['cards_missing_oracle_text']}")


def import_scryfall_metadata(set_code="msh", output_path=DEFAULT_METADATA_PATH, fetch_page=fetch_json, print_summary=True) -> dict:
    cards = fetch_scryfall_cards(set_code, fetch_page=fetch_page)
    write_card_metadata(cards, output_path)
    summary = build_scryfall_metadata_summary(cards, output_path=output_path)
    if print_summary:
        print_scryfall_metadata_summary(summary)
    return {"cards": cards, "summary": summary}


def display_mana_cost(mana_cost, is_land=False) -> str:
    if is_land and not mana_cost:
        return "Land"
    if not mana_cost:
        return ""
    return re.sub(r"\{([^}]+)\}", r"\1", mana_cost)


def _front_face(card: dict) -> dict:
    faces = card.get("card_faces") or []
    return faces[0] if faces else {}


def _field_with_front_face_fallback(card: dict, field: str):
    value = card.get(field)
    if value not in (None, ""):
        return value
    return _front_face(card).get(field)


def _type_flags(type_line) -> dict:
    type_text = type_line or ""
    is_land = "Land" in type_text
    is_creature = "Creature" in type_text
    is_instant = "Instant" in type_text
    is_sorcery = "Sorcery" in type_text
    is_artifact = "Artifact" in type_text
    is_enchantment = "Enchantment" in type_text
    return {
        "is_land": is_land,
        "is_creature": is_creature,
        "is_instant": is_instant,
        "is_sorcery": is_sorcery,
        "is_artifact": is_artifact,
        "is_enchantment": is_enchantment,
        "is_spell": not is_land,
    }


def process_card_metadata_record(card: dict) -> dict:
    type_line = _field_with_front_face_fallback(card, "type_line")
    flags = _type_flags(type_line)
    mana_cost = _field_with_front_face_fallback(card, "mana_cost")
    oracle_text = _field_with_front_face_fallback(card, "oracle_text")

    processed = {
        "name": card.get("name"),
        "mana_cost": mana_cost or "",
        "display_cost": display_mana_cost(mana_cost, is_land=flags["is_land"]),
        "mana_value": card.get("cmc"),
        "colors": card.get("colors") or [],
        "color_identity": card.get("color_identity") or [],
        "type_line": type_line or "",
        "oracle_text": oracle_text or "",
        "rarity": card.get("rarity"),
        "set": card.get("set"),
        "collector_number": card.get("collector_number"),
        "layout": card.get("layout"),
        **flags,
    }

    if card.get("card_faces"):
        processed["card_faces"] = card["card_faces"]

    return processed


def process_card_metadata(cards: list) -> list:
    return [process_card_metadata_record(card) for card in cards]


def write_processed_cards(cards: list, path=DEFAULT_PROCESSED_CARDS_PATH) -> None:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as json_file:
        json.dump(cards, json_file, indent=2, sort_keys=True)
        json_file.write("\n")


def build_processed_cards_summary(raw_cards: list, processed_cards: list, output_path=DEFAULT_PROCESSED_CARDS_PATH) -> dict:
    return {
        "loaded_cards": len(raw_cards),
        "output_path": str(output_path).replace("\\", "/"),
        "processed_cards": len(processed_cards),
        "lands": sum(1 for card in processed_cards if card.get("is_land")),
        "creatures": sum(1 for card in processed_cards if card.get("is_creature")),
        "cards_with_card_faces": sum(1 for card in processed_cards if card.get("card_faces")),
        "cards_missing_mana_cost": sum(1 for card in processed_cards if not card.get("mana_cost")),
        "cards_missing_oracle_text": sum(1 for card in processed_cards if not card.get("oracle_text")),
    }


def print_processed_cards_summary(summary: dict) -> None:
    print(f"Loaded {summary['loaded_cards']} Scryfall card objects")
    print(f"Wrote {summary['output_path']}")
    print(f"Processed {summary['processed_cards']} card records")
    print(f"Lands: {summary['lands']}")
    print(f"Creatures: {summary['creatures']}")
    print(f"Cards with card_faces: {summary['cards_with_card_faces']}")
    print(f"Cards with missing mana_cost: {summary['cards_missing_mana_cost']}")
    print(f"Cards with missing oracle_text after face fallback: {summary['cards_missing_oracle_text']}")


def process_metadata_file(
    input_path=DEFAULT_METADATA_PATH,
    output_path=DEFAULT_PROCESSED_CARDS_PATH,
    print_summary=True,
) -> dict:
    with open(input_path, encoding="utf-8") as json_file:
        raw_cards = json.load(json_file)

    if isinstance(raw_cards, dict):
        raw_cards = raw_cards.get("data", [])

    processed_cards = process_card_metadata(raw_cards)
    write_processed_cards(processed_cards, output_path)
    summary = build_processed_cards_summary(raw_cards, processed_cards, output_path=output_path)
    if print_summary:
        print_processed_cards_summary(summary)
    return {"cards": processed_cards, "summary": summary}


def load_card_metadata(path=DEFAULT_METADATA_PATH) -> list:
    """Load a local Scryfall-style metadata JSON list and attach normalized names."""
    with open(path, encoding="utf-8") as json_file:
        data = json.load(json_file)

    if isinstance(data, dict):
        data = data.get("data", [])

    rows = []
    for item in data:
        row = dict(item)
        name = _get_field(row, ["name", "card_name", "card", "Name"])
        row["normalized_name"] = normalize_card_name(name)
        rows.append(row)
    return rows


def join_card_data(stats_rows: list, metadata_rows: list) -> dict:
    """Join stat and metadata rows by normalized card name."""
    stats_by_name = {row["normalized_name"]: row for row in stats_rows if row.get("normalized_name")}
    metadata_by_name = {row["normalized_name"]: row for row in metadata_rows if row.get("normalized_name")}

    matched_names = sorted(set(stats_by_name) & set(metadata_by_name))
    unmatched_stats = sorted(set(stats_by_name) - set(metadata_by_name))
    unmatched_metadata = sorted(set(metadata_by_name) - set(stats_by_name))

    combined = []
    for normalized_name in matched_names:
        metadata = metadata_by_name[normalized_name]
        stats = stats_by_name[normalized_name]
        combined.append({
            "name": metadata.get("name") or stats.get("Name") or stats.get("name"),
            "normalized_name": normalized_name,
            "metadata": metadata,
            "stats": stats,
        })

    return {
        "combined_cards": combined,
        "summary": {
            "stat_rows": len(stats_rows),
            "metadata_rows": len(metadata_rows),
            "matched_cards": len(combined),
            "unmatched_stats_rows": len(unmatched_stats),
            "unmatched_metadata_rows": len(unmatched_metadata),
            "unmatched_stats_names": unmatched_stats,
            "unmatched_metadata_names": unmatched_metadata,
        },
    }


def write_combined_cards(joined: dict, path=DEFAULT_OUTPUT_PATH) -> None:
    """Write combined card data to a local JSON file."""
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as json_file:
        json.dump(joined["combined_cards"], json_file, indent=2, sort_keys=True)
        json_file.write("\n")


def print_import_summary(summary: dict) -> None:
    print(f"Loaded {summary['stat_rows']} card stat rows")
    print(f"Loaded {summary['metadata_rows']} metadata rows")
    print(f"Matched {summary['matched_cards']} cards")
    print(f"Unmatched stats rows: {summary['unmatched_stats_rows']}")
    print(f"Unmatched metadata rows: {summary['unmatched_metadata_rows']}")


def import_local_card_data(
    stats_path=DEFAULT_STATS_PATH,
    metadata_path=DEFAULT_METADATA_PATH,
    output_path=DEFAULT_OUTPUT_PATH,
    print_summary=True,
) -> dict:
    """Load, join, write, and optionally summarize local card import data."""
    stats_rows = load_card_stats(stats_path)
    metadata_rows = load_card_metadata(metadata_path)
    joined = join_card_data(stats_rows, metadata_rows)
    write_combined_cards(joined, output_path)
    if print_summary:
        print_import_summary(joined["summary"])
    return joined


def parse_args(args=None):
    parser = argparse.ArgumentParser(description="Local mulligan-coach data importer utilities")
    parser.add_argument("--fetch-scryfall", metavar="SET_CODE", help="Fetch Scryfall metadata for a set code, e.g. msh")
    parser.add_argument("--metadata-output", default=str(DEFAULT_METADATA_PATH), help="Path for fetched Scryfall metadata JSON")
    parser.add_argument("--process-metadata", action="store_true", help="Process Scryfall metadata into app-friendly card records")
    parser.add_argument("--processed-output", default=str(DEFAULT_PROCESSED_CARDS_PATH), help="Path for processed card metadata JSON")
    return parser.parse_args(args)


def main(args=None) -> int:
    parsed = parse_args(args)
    if parsed.fetch_scryfall:
        import_scryfall_metadata(parsed.fetch_scryfall, output_path=Path(parsed.metadata_output))
    elif parsed.process_metadata:
        process_metadata_file(input_path=Path(parsed.metadata_output), output_path=Path(parsed.processed_output))
    else:
        summarize_card_stats()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
