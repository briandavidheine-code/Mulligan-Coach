import argparse
import csv
import json
import re
import sys
import unicodedata
import urllib.parse
import urllib.request
from pathlib import Path

DEFAULT_STATS_PATH = Path("data/card_stats.csv")
DEFAULT_METADATA_PATH = Path("data/card_metadata.json")
DEFAULT_PROCESSED_CARDS_PATH = Path("data/processed_cards.json")
DEFAULT_OUTPUT_PATH = Path("data/combined_cards.json")
DEFAULT_TAGGED_CARDS_PATH = Path("data/tagged_cards.json")
DEFAULT_TAGGED_WIDE_CSV_PATH = Path("data/tagged_cards_wide.csv")
DEFAULT_TAGGED_BY_TAG_CSV_PATH = Path("data/tagged_cards_by_tag.csv")
DEFAULT_ROLE_AUDIT_REPORT_PATH = Path("data/role_audit_report.md")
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


COMBINED_METADATA_FIELDS = [
    "mana_cost",
    "display_cost",
    "mana_value",
    "colors",
    "color_identity",
    "type_line",
    "oracle_text",
    "rarity",
    "set",
    "collector_number",
    "layout",
    "is_land",
    "is_creature",
    "is_instant",
    "is_sorcery",
    "is_artifact",
    "is_enchantment",
    "is_spell",
    "card_faces",
    "parent_name",
    "matched_face_name",
]

COMBINED_STATS_FIELDS = [
    "ALSA",
    "ATA",
    "# GP",
    "GP WR",
    "# OH",
    "OH WR",
    "# GIH",
    "GIH WR",
    "# GNS",
    "GNS WR",
    "IIH",
]


def _metadata_aliases_for_row(row: dict, source_index: int) -> list:
    aliases = []
    parent_name = row.get("name")
    parent_normalized = row.get("normalized_name") or normalize_card_name(parent_name)
    base = dict(row)
    base["normalized_name"] = parent_normalized
    base["parent_name"] = parent_name
    base["matched_face_name"] = None
    base["_metadata_source_index"] = source_index
    aliases.append(base)

    for face in row.get("card_faces") or []:
        face_name = face.get("name")
        face_normalized = normalize_card_name(face_name)
        if not face_normalized or face_normalized == parent_normalized:
            continue

        face_type_line = face.get("type_line") or row.get("type_line") or ""
        face_flags = _type_flags(face_type_line)
        face_mana_cost = face.get("mana_cost") if face.get("mana_cost") not in (None, "") else row.get("mana_cost")
        alias = dict(row)
        alias.update({
            "name": face_name,
            "normalized_name": face_normalized,
            "parent_name": parent_name,
            "matched_face_name": face_name,
            "mana_cost": face_mana_cost or "",
            "display_cost": display_mana_cost(face_mana_cost, is_land=face_flags["is_land"]),
            "mana_value": row.get("mana_value"),
            "colors": face.get("colors") or row.get("colors") or [],
            "color_identity": row.get("color_identity") or [],
            "type_line": face_type_line,
            "oracle_text": face.get("oracle_text") or row.get("oracle_text") or "",
            "_metadata_source_index": source_index,
            **face_flags,
        })
        aliases.append(alias)

    return aliases


def _metadata_by_normalized_name(metadata_rows: list) -> tuple:
    metadata_by_name = {}
    duplicate_records = []
    seen_duplicates = set()

    for source_index, row in enumerate(metadata_rows):
        for alias in _metadata_aliases_for_row(row, source_index):
            normalized_name = alias.get("normalized_name")
            if not normalized_name:
                continue
            if normalized_name in metadata_by_name:
                if normalized_name not in seen_duplicates:
                    existing = metadata_by_name[normalized_name]
                    duplicate_records.append({
                        "normalized_name": normalized_name,
                        "name": existing.get("name"),
                        "collector_number": existing.get("collector_number"),
                        "layout": existing.get("layout"),
                        "type_line": existing.get("type_line"),
                    })
                    seen_duplicates.add(normalized_name)
                duplicate_records.append({
                    "normalized_name": normalized_name,
                    "name": alias.get("name"),
                    "collector_number": alias.get("collector_number"),
                    "layout": alias.get("layout"),
                    "type_line": alias.get("type_line"),
                })
                continue
            metadata_by_name[normalized_name] = alias

    duplicate_names = sorted({record["normalized_name"] for record in duplicate_records})
    return metadata_by_name, duplicate_names, duplicate_records


def build_combined_card_record(normalized_name: str, stats: dict, metadata: dict) -> dict:
    record = {
        "name": metadata.get("name") or stats.get("Name") or stats.get("name"),
        "normalized_name": normalized_name,
    }

    for field in COMBINED_METADATA_FIELDS:
        record[field] = metadata.get(field)

    for field in COMBINED_STATS_FIELDS:
        record[field] = stats.get(field)

    return record


def build_top_combined_cards_preview(combined_cards: list, min_gih=MIN_GIH_SAMPLE_SIZE, limit=10) -> list:
    eligible = [
        card for card in combined_cards
        if card.get("GIH WR") is not None and card.get("# GIH") is not None and card["# GIH"] >= min_gih
    ]
    return sorted(
        eligible,
        key=lambda card: (card["GIH WR"], card.get("name") or ""),
        reverse=True,
    )[:limit]


def join_card_data(stats_rows: list, metadata_rows: list) -> dict:
    """Join typed 17Lands stats with processed Scryfall metadata by normalized name or face name."""
    stats_by_name = {row["normalized_name"]: row for row in stats_rows if row.get("normalized_name")}
    metadata_by_name, duplicate_metadata_names, duplicate_metadata_records = _metadata_by_normalized_name(metadata_rows)

    matched_names = sorted(set(stats_by_name) & set(metadata_by_name))
    stats_names = set(stats_by_name)
    unmatched_stats = sorted(stats_names - set(metadata_by_name))
    unmatched_metadata_indexes = []
    for index, row in enumerate(metadata_rows):
        alias_names = {
            alias.get("normalized_name")
            for alias in _metadata_aliases_for_row(row, index)
            if alias.get("normalized_name")
        }
        if not alias_names & stats_names:
            unmatched_metadata_indexes.append(index)
    unmatched_metadata = sorted(
        metadata_rows[index].get("normalized_name") or normalize_card_name(metadata_rows[index].get("name"))
        for index in unmatched_metadata_indexes
    )

    combined = [
        build_combined_card_record(normalized_name, stats_by_name[normalized_name], metadata_by_name[normalized_name])
        for normalized_name in matched_names
    ]

    return {
        "combined_cards": combined,
        "summary": {
            "stat_rows": len(stats_rows),
            "metadata_rows": len(metadata_rows),
            "matched_cards": len(combined),
            "unmatched_stats_rows": len(unmatched_stats),
            "unmatched_metadata_rows": len(unmatched_metadata_indexes),
            "duplicate_metadata_names": len(duplicate_metadata_names),
            "cards_with_gih_wr_and_metadata": sum(1 for card in combined if card.get("GIH WR") is not None),
            "unmatched_stats_names": unmatched_stats,
            "unmatched_metadata_names": unmatched_metadata,
            "duplicate_metadata_normalized_names": duplicate_metadata_names,
            "duplicate_metadata_records": duplicate_metadata_records,
        },
    }


def _top_unmatched_stats_rows(stats_rows: list, unmatched_names: list, limit=20) -> list:
    unmatched = set(unmatched_names)
    rows = [
        row for row in stats_rows
        if row.get("normalized_name") in unmatched and row.get("# GIH") is not None and row["# GIH"] >= MIN_GIH_SAMPLE_SIZE
    ]
    return sorted(rows, key=lambda row: (row.get("GIH WR") is not None, row.get("GIH WR") or -1, row.get("# GIH") or 0), reverse=True)[:limit]


def _unmatched_metadata_rows(metadata_rows: list, unmatched_names: list, limit=20) -> list:
    unmatched = set(unmatched_names)
    rows = [
        row for row in metadata_rows
        if (row.get("normalized_name") or normalize_card_name(row.get("name"))) in unmatched
    ]
    return rows[:limit]


def _lookup_diagnostics(names: list, stats_rows: list, metadata_rows: list, combined_cards: list) -> list:
    stats_by_name = {row.get("normalized_name"): row for row in stats_rows}
    metadata_by_name, _, _ = _metadata_by_normalized_name(metadata_rows)
    combined_by_name = {card.get("normalized_name"): card for card in combined_cards}
    diagnostics = []
    for name in names:
        normalized = normalize_card_name(name)
        stats = stats_by_name.get(normalized)
        metadata = metadata_by_name.get(normalized)
        combined = combined_by_name.get(normalized)
        diagnostics.append({
            "name": name,
            "normalized_name": normalized,
            "has_stats": stats is not None,
            "has_metadata": metadata is not None,
            "is_combined": combined is not None,
            "stats_gih_wr": stats.get("GIH WR") if stats else None,
            "stats_gih": stats.get("# GIH") if stats else None,
            "metadata_name": metadata.get("name") if metadata else None,
            "parent_name": metadata.get("parent_name") if metadata else None,
            "matched_face_name": metadata.get("matched_face_name") if metadata else None,
            "collector_number": metadata.get("collector_number") if metadata else None,
            "layout": metadata.get("layout") if metadata else None,
            "type_line": metadata.get("type_line") if metadata else None,
        })
    return diagnostics


AUDIT_LOOKUP_NAMES = [
    "Jennifer Walters",
    "The Sensational She-Hulk",
    "Bruce Banner",
    "The Incredible Hulk",
    "King T'Challa",
    "Black Panther, Hope Enduring",
    "Monica Rambeau",
    "Photon, Living Light",
    "Tony Stark",
    "The Invincible Iron Man",
]


def build_combined_data_audit(stats_rows: list, metadata_rows: list, joined: dict) -> dict:
    summary = joined["summary"]
    return {
        "top_unmatched_stats": _top_unmatched_stats_rows(stats_rows, summary["unmatched_stats_names"]),
        "top_unmatched_metadata": _unmatched_metadata_rows(metadata_rows, summary["unmatched_metadata_names"]),
        "duplicate_metadata_records": summary.get("duplicate_metadata_records", []),
        "lookup_diagnostics": _lookup_diagnostics(AUDIT_LOOKUP_NAMES, stats_rows, metadata_rows, joined["combined_cards"]),
    }


def print_combined_data_audit(audit: dict) -> None:
    print(f"Top 20 unmatched 17Lands stats rows (# GIH >= {MIN_GIH_SAMPLE_SIZE}):")
    if not audit["top_unmatched_stats"]:
        print("No unmatched high-sample stats rows")
    for index, row in enumerate(audit["top_unmatched_stats"], start=1):
        print(f"{index}. {row.get('Name')} - {row.get('GIH WR')}% GIH WR over {row.get('# GIH')} GIH")

    print()
    print("Top 20 unmatched processed metadata rows:")
    if not audit["top_unmatched_metadata"]:
        print("No unmatched metadata rows")
    for index, row in enumerate(audit["top_unmatched_metadata"], start=1):
        print(f"{index}. {row.get('name')} - {row.get('collector_number')} - {row.get('layout')} - {row.get('type_line')}")

    print()
    print("Duplicate metadata names:")
    if not audit["duplicate_metadata_records"]:
        print("No duplicate metadata names")
    for record in audit["duplicate_metadata_records"][:40]:
        print(f"- {record.get('name')} - {record.get('collector_number')} - {record.get('layout')} - {record.get('type_line')}")

    print()
    print("Specific lookup diagnostics:")
    for item in audit["lookup_diagnostics"]:
        print(
            f"- {item['name']}: stats={item['has_stats']} metadata={item['has_metadata']} combined={item['is_combined']} "
            f"GIH WR={item['stats_gih_wr']} # GIH={item['stats_gih']} metadata_name={item['metadata_name']} "
            f"parent={item['parent_name']} face={item['matched_face_name']} collector={item['collector_number']} "
            f"layout={item['layout']} type={item['type_line']}"
        )
def write_combined_cards(joined: dict, path=DEFAULT_OUTPUT_PATH) -> None:
    """Write combined card data to a local JSON file."""
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as json_file:
        json.dump(joined["combined_cards"], json_file, indent=2, sort_keys=True)
        json_file.write("\n")


def print_combined_card_data_summary(summary: dict, preview_cards: list, output_path=DEFAULT_OUTPUT_PATH) -> None:
    print(f"Loaded {summary['stat_rows']} stat rows")
    print(f"Loaded {summary['metadata_rows']} processed metadata rows")
    print(f"Wrote {str(output_path).replace('\\', '/')}")
    print(f"Matched {summary['matched_cards']} cards")
    print(f"Stats rows without metadata: {summary['unmatched_stats_rows']}")
    print(f"Metadata rows without stats: {summary['unmatched_metadata_rows']}")
    print(f"Duplicate metadata names: {summary['duplicate_metadata_names']}")
    print(f"Cards with GIH WR and metadata: {summary['cards_with_gih_wr_and_metadata']}")
    print()
    print(f"Top combined cards by GIH WR (# GIH >= {MIN_GIH_SAMPLE_SIZE}):")
    if not preview_cards:
        print("No cards found")
        return
    for index, card in enumerate(preview_cards, start=1):
        print(
            f"{index}. {card.get('name')} - {card.get('display_cost')} - "
            f"{card.get('type_line')} - {card.get('GIH WR')}% GIH WR over {card.get('# GIH')} GIH"
        )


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


def combine_card_data(
    stats_path=DEFAULT_STATS_PATH,
    metadata_path=DEFAULT_PROCESSED_CARDS_PATH,
    output_path=DEFAULT_OUTPUT_PATH,
    print_summary=True,
) -> dict:
    stats_rows = load_card_stats(stats_path)
    metadata_rows = load_card_metadata(metadata_path)
    joined = join_card_data(stats_rows, metadata_rows)
    write_combined_cards(joined, output_path)
    preview_cards = build_top_combined_cards_preview(joined["combined_cards"])
    if print_summary:
        print_combined_card_data_summary(joined["summary"], preview_cards, output_path=output_path)
    return {**joined, "preview_cards": preview_cards}

ROLE_TAGS = [
    "land",
    "basic_landcycler",
    "mana_dork",
    "mana_rock",
    "conditional_mana_source",
    "treasure_maker",
    "card_draw",
    "hand_reload",
    "rummage_or_loot",
    "surveil_or_scry",
    "cost_reduction",
    "library_selection",
    "tutor_land",
    "extra_land_or_ramp",
    "opening_hand_special",
]

ROLE_TAG_PREVIEW_TAGS = [
    "basic_landcycler",
    "mana_dork",
    "mana_rock",
    "treasure_maker",
    "card_draw",
    "hand_reload",
    "rummage_or_loot",
    "surveil_or_scry",
    "tutor_land",
    "extra_land_or_ramp",
    "opening_hand_special",
]


def detect_role_tags(card: dict) -> list:
    oracle_text = (card.get("oracle_text") or "").casefold()
    type_line = (card.get("type_line") or "").casefold()
    tags = []

    if "land" in type_line:
        tags.append("land")
    if "basic landcycling" in oracle_text:
        tags.append("basic_landcycler")
    if card.get("is_creature") and "{t}: add" in oracle_text:
        tags.append("mana_dork")
    if card.get("is_artifact") and not card.get("is_creature") and "{t}: add" in oracle_text:
        tags.append("mana_rock")
    if (
        "spend this mana only" in oracle_text
        or "activate only if" in oracle_text
        or "if you control a basic land" in oracle_text
    ):
        tags.append("conditional_mana_source")
    if "treasure token" in oracle_text:
        tags.append("treasure_maker")
    if re.search(r"draw (a|two|three|[0-9]+|x) cards?", oracle_text) or "draw that many cards" in oracle_text:
        tags.append("card_draw")
    if "exile all the cards from your hand" in oracle_text and "draw that many cards" in oracle_text:
        tags.append("hand_reload")
    if (
        "draw a card, then discard" in oracle_text
        or "discard a card, then draw" in oracle_text
        or "connive" in oracle_text
    ):
        tags.append("rummage_or_loot")
    if "scry" in oracle_text or "surveil" in oracle_text:
        tags.append("surveil_or_scry")
    if "costs {1} less" in oracle_text or "costs {2} less" in oracle_text or "improvise" in oracle_text:
        tags.append("cost_reduction")
    if "look at the top" in oracle_text and "put" in oracle_text and "into your hand" in oracle_text:
        tags.append("library_selection")
    if "search your library for a basic land" in oracle_text or "search your library for a land" in oracle_text:
        tags.append("tutor_land")
    if (
        "put a land card from your hand onto the battlefield" in oracle_text
        or "put a land card onto the battlefield" in oracle_text
        or "you may play lands from" in oracle_text
    ):
        tags.append("extra_land_or_ramp")
    if "opening hand" in oracle_text:
        tags.append("opening_hand_special")

    return tags


def _extract_basic_landcycling_detail(oracle_text: str):
    match = re.search(r"Basic landcycling \{([^}]+)\}", oracle_text or "", flags=re.IGNORECASE)
    if not match:
        return None
    cost = match.group(1)
    if cost.isdigit():
        cost = int(cost)
    return {
        "cost": cost,
        "target": "basic land",
        "requires_mana_before_helping": True,
    }


def _extract_line_containing(oracle_text: str, patterns: list):
    for line in (oracle_text or "").splitlines():
        line_folded = line.casefold()
        if any(pattern in line_folded for pattern in patterns):
            return line.strip()
    return None


def _numeric_mana_value(card: dict):
    try:
        return float(card.get("mana_value"))
    except (TypeError, ValueError):
        return None


def _extract_produced_mana(raw_text: str, scope: str) -> list:
    if scope in {"universal_any_color", "universal_variable"}:
        return ["any_color"]
    symbols = re.findall(r"\{([WUBRGC])\}", raw_text or "")
    return symbols


def _extract_mana_restrictions(raw_text: str) -> list:
    restrictions = []
    for sentence in re.split(r"(?<=[.!?])\s+", raw_text or ""):
        folded = sentence.casefold()
        if (
            "can't be spent" in folded
            or "spend this mana only" in folded
            or "activate only if" in folded
            or "if you control a basic land" in folded
        ):
            restrictions.append(sentence.strip())
    return restrictions


def _mana_ability_timing(card: dict, mana_value) -> str:
    oracle_text = (card.get("oracle_text") or "").casefold()
    if "enters tapped" in oracle_text:
        return "enters_tapped"
    if card.get("is_creature"):
        return "summoning_sick_creature"
    if card.get("is_artifact"):
        return "immediate_noncreature_artifact"
    if mana_value is not None and mana_value >= 4:
        return "late_or_expensive"
    return "unknown"


def build_mana_ability_detail(card: dict, raw_text: str) -> dict:
    oracle_text = (card.get("oracle_text") or "").casefold()
    raw_text_folded = (raw_text or "").casefold()
    mana_text = f"{raw_text_folded}\n{oracle_text}"

    if "nonartifact spell" in mana_text:
        scope = "artifact_only"
    elif "activate abilities of creature sources" in mana_text:
        scope = "creature_ability_only"
    elif re.search(r"\badd x mana\b", mana_text) or "where x is" in mana_text:
        scope = "universal_variable"
    elif "spend this mana only" in mana_text or "activate only if" in mana_text or "if you control a basic land" in mana_text:
        scope = "conditional_unknown"
    elif "one mana of any color" in mana_text or "any one color" in mana_text:
        scope = "universal_any_color"
    elif re.search(r"\{C\}(?:\{C\})*", raw_text or ""):
        scope = "colorless_only"
    elif re.search(r"\{[WUBRG]\}", raw_text or ""):
        scope = "color_specific"
    else:
        scope = "conditional_unknown"

    mana_value = _numeric_mana_value(card)
    timing = _mana_ability_timing(card, mana_value)
    produces = _extract_produced_mana(raw_text, scope)
    restrictions = _extract_mana_restrictions(raw_text)
    early_mana_access = (
        mana_value is not None
        and mana_value <= 2
        and timing != "enters_tapped"
        and not restrictions
        and scope in {"universal_any_color", "color_specific"}
    )

    detail = {
        "raw_text": raw_text,
        "scope": scope,
        "timing": timing,
        "early_mana_access": early_mana_access,
    }
    if produces:
        detail["produces"] = produces
    if restrictions:
        detail["restrictions"] = restrictions
    return detail


def build_smoothing_detail(card: dict, role_tags: list) -> dict:
    oracle_text = card.get("oracle_text") or ""
    oracle_folded = oracle_text.casefold()
    if "hand_reload" in role_tags:
        return {
            "kind": "hand_reload",
            "timing": "turn_3_plus",
            "requires_mana": 3,
            "better_with_more_cards_in_hand": True,
            "opening_hand_note": "Can bail out a poor hand after reaching 3 mana, but does not fix missing early lands before then.",
        }
    if re.search(r"\{X\}\{X\}, \{T\}: Draw X cards", oracle_text, flags=re.IGNORECASE):
        return {
            "kind": "activated_draw_engine",
            "timing": "early_if_cast_turn_1",
            "requires_tap": True,
            "requires_surviving": True,
            "earliest_relevant_turn": 2,
            "opening_hand_note": "Can draw 1 on turn 2 if cast on turn 1 and two mana is available.",
        }
    if "card_draw" in role_tags:
        raw_text = _extract_line_containing(oracle_text, ["draw"])
        detail = {"kind": "card_draw"}
        if raw_text:
            detail["raw_text"] = raw_text
        return detail
    return {}

def build_role_details(card: dict, role_tags: list) -> dict:
    oracle_text = card.get("oracle_text") or ""
    details = {}

    if "basic_landcycler" in role_tags:
        detail = _extract_basic_landcycling_detail(oracle_text)
        if detail:
            details["basic_landcycling"] = detail

    if "card_draw" in role_tags or "hand_reload" in role_tags:
        detail = build_smoothing_detail(card, role_tags)
        if detail:
            details["smoothing"] = detail

    if "mana_dork" in role_tags or "mana_rock" in role_tags:
        raw_text = _extract_line_containing(oracle_text, ["{t}: add"])
        if raw_text:
            details["mana_ability"] = build_mana_ability_detail(card, raw_text)

    if "conditional_mana_source" in role_tags:
        raw_text = _extract_line_containing(oracle_text, ["spend this mana only", "activate only if", "if you control a basic land"])
        if raw_text:
            details["conditional_mana"] = {"raw_text": raw_text}

    return details


def opening_hand_relevance(role_tags: list, role_details: dict | None = None):
    tags = set(role_tags)
    mana_ability = (role_details or {}).get("mana_ability", {})
    if "opening_hand_special" in tags:
        return "direct"
    if "basic_landcycler" in tags or mana_ability.get("early_mana_access"):
        return "mana_access"
    if tags & {"card_draw", "hand_reload", "rummage_or_loot", "surveil_or_scry"}:
        return "smoothing"
    if tags:
        return "context"
    return None


def tag_card_roles(cards: list) -> list:
    tagged_cards = []
    for card in cards:
        tagged = dict(card)
        role_tags = detect_role_tags(card)
        tagged["role_tags"] = role_tags
        tagged["role_details"] = build_role_details(card, role_tags)
        relevance = opening_hand_relevance(role_tags, tagged["role_details"])
        if relevance:
            tagged["opening_hand_relevance"] = relevance
        else:
            tagged.pop("opening_hand_relevance", None)
        tagged_cards.append(tagged)
    return tagged_cards

def write_tagged_cards(cards: list, path=DEFAULT_TAGGED_CARDS_PATH) -> None:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as json_file:
        json.dump(cards, json_file, indent=2, sort_keys=True)
        json_file.write("\n")


def build_role_tag_summary(cards: list, output_path=DEFAULT_TAGGED_CARDS_PATH) -> dict:
    counts = {tag: 0 for tag in ROLE_TAGS}
    previews = {tag: [] for tag in ROLE_TAG_PREVIEW_TAGS}
    basic_landcyclers = []
    relevance_counts = {"mana_access": 0, "smoothing": 0, "direct": 0}

    for card in cards:
        for tag in card.get("role_tags", []):
            counts[tag] += 1
            if tag in previews and len(previews[tag]) < 10:
                previews[tag].append(card.get("name"))
        if "basic_landcycler" in card.get("role_tags", []):
            basic_landcyclers.append({
                "name": card.get("name"),
                "cost": card.get("role_details", {}).get("basic_landcycling", {}).get("cost"),
            })
        relevance = card.get("opening_hand_relevance")
        if relevance in relevance_counts:
            relevance_counts[relevance] += 1

    return {
        "loaded_cards": len(cards),
        "output_path": str(output_path).replace("\\", "/"),
        "tag_counts": counts,
        "previews": previews,
        "basic_landcyclers": basic_landcyclers,
        "relevance_counts": relevance_counts,
    }


def print_role_tag_summary(summary: dict) -> None:
    print(f"Loaded {summary['loaded_cards']} combined cards")
    print(f"Wrote {summary['output_path']}")
    print("Role tag counts:")
    for tag in ROLE_TAGS:
        print(f"{tag}: {summary['tag_counts'][tag]}")
    print()
    print(f"Basic landcyclers: {summary['tag_counts']['basic_landcycler']}")
    for card in summary["basic_landcyclers"]:
        print(f"- {card['name']}: {card['cost']}")
    print(f"Mana access cards: {summary['relevance_counts']['mana_access']}")
    print(f"Smoothing cards: {summary['relevance_counts']['smoothing']}")
    print(f"Direct opening-hand cards: {summary['relevance_counts']['direct']}")
    print()
    print("Role tag previews:")
    for tag in ROLE_TAG_PREVIEW_TAGS:
        names = summary["previews"][tag]
        print(f"{tag}:")
        if not names:
            print("  No cards found")
        for name in names:
            print(f"  - {name}")

PRESERVED_ROLE_FIELDS = ["role_tags", "role_details", "opening_hand_relevance"]


def existing_role_fields_by_name(path) -> dict:
    path = Path(path)
    if not path.exists():
        return {}
    existing_cards = load_combined_cards(path)
    by_name = {}
    for card in existing_cards:
        normalized = card.get("normalized_name") or normalize_card_name(card.get("name"))
        if normalized:
            by_name[normalized] = {field: card[field] for field in PRESERVED_ROLE_FIELDS if field in card}
    return by_name


def preserve_existing_role_fields(tagged_cards: list, existing_roles: dict) -> list:
    if not existing_roles:
        return tagged_cards
    preserved_cards = []
    for card in tagged_cards:
        preserved = dict(card)
        normalized = preserved.get("normalized_name") or normalize_card_name(preserved.get("name"))
        previous = existing_roles.get(normalized, {})
        if "role_tags" in previous:
            for field in PRESERVED_ROLE_FIELDS:
                if field in previous:
                    preserved[field] = previous[field]
                elif field in preserved:
                    preserved.pop(field, None)
        preserved_cards.append(preserved)
    return preserved_cards


def tag_card_roles_file(
    input_path=DEFAULT_OUTPUT_PATH,
    output_path=DEFAULT_TAGGED_CARDS_PATH,
    print_summary=True,
) -> dict:
    cards = load_combined_cards(input_path)
    existing_roles = existing_role_fields_by_name(output_path)
    tagged_cards = preserve_existing_role_fields(tag_card_roles(cards), existing_roles)
    write_tagged_cards(tagged_cards, output_path)
    summary = build_role_tag_summary(tagged_cards, output_path=output_path)
    if print_summary:
        print_role_tag_summary(summary)
    return {"cards": tagged_cards, "summary": summary}

TAGGED_CSV_BASE_COLUMNS = [
    "name",
    "display_cost",
    "mana_value",
    "type_line",
    "rarity",
    "GIH WR",
    "# GIH",
    "OH WR",
    "IIH",
    "opening_hand_relevance",
    "role_tags",
]

TAGGED_CSV_TAG_COLUMNS = [f"tag_{tag}" for tag in ROLE_TAGS]
TAGGED_WIDE_CSV_COLUMNS = TAGGED_CSV_BASE_COLUMNS + TAGGED_CSV_TAG_COLUMNS + ["basic_landcycling_cost"]
TAGGED_BY_TAG_CSV_COLUMNS = [
    "role_tag",
    "name",
    "display_cost",
    "mana_value",
    "type_line",
    "rarity",
    "GIH WR",
    "# GIH",
    "OH WR",
    "IIH",
    "opening_hand_relevance",
    "basic_landcycling_cost",
]


def _basic_landcycling_cost(card: dict):
    return card.get("role_details", {}).get("basic_landcycling", {}).get("cost", "")


def tagged_card_to_wide_csv_row(card: dict) -> dict:
    role_tags = card.get("role_tags") or []
    role_tag_set = set(role_tags)
    row = {}
    for column in TAGGED_CSV_BASE_COLUMNS:
        value = card.get(column)
        if column == "role_tags":
            value = ", ".join(role_tags)
        row[column] = "" if value is None else value

    for tag in ROLE_TAGS:
        row[f"tag_{tag}"] = "TRUE" if tag in role_tag_set else "FALSE"

    row["basic_landcycling_cost"] = _basic_landcycling_cost(card)
    return row


def tagged_card_to_by_tag_csv_rows(card: dict) -> list:
    rows = []
    for role_tag in card.get("role_tags") or []:
        row = {"role_tag": role_tag}
        for column in TAGGED_BY_TAG_CSV_COLUMNS:
            if column == "role_tag":
                continue
            if column == "basic_landcycling_cost":
                value = _basic_landcycling_cost(card)
            else:
                value = card.get(column)
            row[column] = "" if value is None else value
        rows.append(row)
    return rows


def write_csv_rows(path, fieldnames, rows) -> None:
    output_path = Path(path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def export_tagged_cards_csv(
    input_path=DEFAULT_TAGGED_CARDS_PATH,
    wide_output_path=DEFAULT_TAGGED_WIDE_CSV_PATH,
    by_tag_output_path=DEFAULT_TAGGED_BY_TAG_CSV_PATH,
    print_summary=True,
) -> dict:
    cards = load_combined_cards(input_path)
    wide_rows = [tagged_card_to_wide_csv_row(card) for card in cards]
    by_tag_rows = [row for card in cards for row in tagged_card_to_by_tag_csv_rows(card)]

    write_csv_rows(wide_output_path, TAGGED_WIDE_CSV_COLUMNS, wide_rows)
    write_csv_rows(by_tag_output_path, TAGGED_BY_TAG_CSV_COLUMNS, by_tag_rows)

    summary = {
        "loaded_cards": len(cards),
        "wide_output_path": str(wide_output_path).replace("\\", "/"),
        "by_tag_output_path": str(by_tag_output_path).replace("\\", "/"),
        "wide_rows": len(wide_rows),
        "by_tag_rows": len(by_tag_rows),
        "wide_columns": len(TAGGED_WIDE_CSV_COLUMNS),
        "by_tag_columns": len(TAGGED_BY_TAG_CSV_COLUMNS),
    }
    if print_summary:
        print(f"Loaded {summary['loaded_cards']} tagged cards")
        print(f"Wrote {summary['wide_output_path']}")
        print(f"Wrote {summary['by_tag_output_path']}")
        print(f"Wide CSV rows: {summary['wide_rows']}")
        print(f"By-tag CSV rows: {summary['by_tag_rows']}")
        print(f"Wide CSV columns: {summary['wide_columns']}")
        print(f"By-tag CSV columns: {summary['by_tag_columns']}")
    return summary

ROLE_AUDIT_SECTIONS = [
    "Early Mana Access",
    "Contextual / Restricted Mana",
    "Basic Landcyclers",
    "Smoothing Cards",
    "Suspicious / Needs Review",
    "Known Context / Future Tags",
    "High-Impact Untagged Cards",
    "Low-Stat Tagged Cards",
]


KNOWN_CONTEXT_FUTURE_TAGS = {
    "the masters of evil": "Plan tutor / archetype context; not current opening-hand smoothing.",
    "vision quest": "Artifact-creature tutor / buildaround context; not current opening-hand smoothing.",
}


def known_context_note(card: dict):
    return KNOWN_CONTEXT_FUTURE_TAGS.get(normalize_card_name(card.get("name")))

def _number_or_none(value):
    try:
        if value is None or value == "":
            return None
        return float(value)
    except (TypeError, ValueError):
        return None


def _markdown_text(value) -> str:
    if value is None:
        return "None"
    if isinstance(value, (dict, list)):
        return json.dumps(value, sort_keys=True, ensure_ascii=False)
    return str(value)


def _markdown_inline(value) -> str:
    return _markdown_text(value).replace("|", "\\|").replace("\n", " ")


def _card_stats_text(card: dict) -> str:
    return f"GIH WR: {_markdown_text(card.get('GIH WR'))}; # GIH: {_markdown_text(card.get('# GIH'))}; OH WR: {_markdown_text(card.get('OH WR'))}; IIH: {_markdown_text(card.get('IIH'))}"


def _card_audit_block(card: dict, extra_lines=None) -> list:
    role_tags = card.get("role_tags") or []
    role_details = card.get("role_details") or {}
    lines = [
        f"- **{_markdown_inline(card.get('name'))}** - {_markdown_inline(card.get('display_cost'))} - {_markdown_inline(card.get('type_line'))}",
        f"  - Stats: {_card_stats_text(card)}",
        f"  - role_tags: {_markdown_text(role_tags)}",
        f"  - role_details: `{_markdown_text(role_details)}`",
    ]
    for line in extra_lines or []:
        lines.append(f"  - {line}")
    oracle_text = _markdown_text(card.get("oracle_text"))
    lines.extend([
        "  - oracle_text:",
        "",
        "    ```text",
        *[f"    {line}" for line in oracle_text.splitlines()],
        "    ```",
    ])
    return lines


def _mana_extra_lines(card: dict) -> list:
    mana_ability = card.get("role_details", {}).get("mana_ability", {})
    lines = []
    for field in ["scope", "timing", "produces", "restrictions", "early_mana_access"]:
        if field in mana_ability:
            lines.append(f"{field}: {_markdown_text(mana_ability.get(field))}")
    return lines


def _basic_landcycler_extra_lines(card: dict) -> list:
    detail = card.get("role_details", {}).get("basic_landcycling", {})
    if not detail:
        return []
    return [f"basic_landcycling_cost: {_markdown_text(detail.get('cost'))}"]


def _has_untagged_role_phrase(oracle_text: str) -> bool:
    oracle_folded = (oracle_text or "").casefold()
    oracle_for_draw = oracle_folded.replace("after your draw step", "").replace("draw your second card", "")
    draw_patterns = [
        r"\bdraw (a|two|three|[0-9]+|x) cards?\b",
        r"\bdraw that many cards\b",
    ]
    if any(re.search(pattern, oracle_for_draw) for pattern in draw_patterns):
        return True
    return any(
        pattern in oracle_folded
        for pattern in ["scry", "surveil", "search your library", "add one mana", "{t}: add", "treasure", "basic landcycling"]
    )


def suspicious_role_audit_reasons(card: dict) -> list:
    role_tags = card.get("role_tags") or []
    role_details = card.get("role_details") or {}
    mana_ability = role_details.get("mana_ability") or {}
    oracle_text = card.get("oracle_text") or ""
    oracle_folded = oracle_text.casefold()
    mana_value = _number_or_none(card.get("mana_value"))
    reasons = []

    if ("mana_dork" in role_tags or "mana_rock" in role_tags) and not mana_ability:
        reasons.append("mana tag is present but role_details.mana_ability is missing")
    if card.get("opening_hand_relevance") == "mana_access" and not mana_ability.get("early_mana_access") and "basic_landcycler" not in role_tags:
        reasons.append("opening_hand_relevance is mana_access without early mana or basic landcycling")
    if mana_value is not None and mana_value >= 4 and card.get("opening_hand_relevance") == "mana_access" and "basic_landcycler" not in role_tags:
        reasons.append("mana_value is 4 or greater but opening_hand_relevance is mana_access")
    if not role_tags and _has_untagged_role_phrase(oracle_text):
        reasons.append("no role_tags but oracle text contains a tag-like phrase")
    if mana_ability.get("scope") == "conditional_unknown":
        reasons.append("mana_ability scope is conditional_unknown")
    if "can't be spent" in oracle_folded and not mana_ability.get("restrictions"):
        reasons.append("oracle text contains can't be spent but restrictions are missing")
    return reasons


def build_role_audit_sections(cards: list) -> dict:
    smoothing_tags = {"card_draw", "hand_reload", "rummage_or_loot", "surveil_or_scry", "library_selection"}
    sections = {section: [] for section in ROLE_AUDIT_SECTIONS}

    for card in cards:
        role_tags = card.get("role_tags") or []
        tag_set = set(role_tags)
        role_details = card.get("role_details") or {}
        mana_ability = role_details.get("mana_ability") or {}
        gih_wr = _number_or_none(card.get("GIH WR"))
        gih_count = _number_or_none(card.get("# GIH"))

        if card.get("opening_hand_relevance") == "mana_access":
            sections["Early Mana Access"].append(card)
        if mana_ability and not mana_ability.get("early_mana_access"):
            sections["Contextual / Restricted Mana"].append(card)
        if "basic_landcycler" in tag_set:
            sections["Basic Landcyclers"].append(card)
        if tag_set & smoothing_tags:
            sections["Smoothing Cards"].append(card)

        known_note = known_context_note(card)
        if known_note:
            known_card = dict(card)
            known_card["known_context_note"] = known_note
            sections["Known Context / Future Tags"].append(known_card)
        else:
            reasons = suspicious_role_audit_reasons(card)
            if reasons:
                suspicious_card = dict(card)
                suspicious_card["audit_reasons"] = reasons
                sections["Suspicious / Needs Review"].append(suspicious_card)
        if not role_tags and gih_wr is not None and gih_count is not None and gih_wr >= 60.0 and gih_count >= 1000:
            sections["High-Impact Untagged Cards"].append(card)
        if role_tags and gih_wr is not None and gih_count is not None and gih_wr <= 50.0 and gih_count >= 1000:
            sections["Low-Stat Tagged Cards"].append(card)

    for section_cards in sections.values():
        section_cards.sort(key=lambda card: (-(card.get("# GIH") or 0), card.get("name") or ""))
    return sections


def render_role_audit_report(cards: list) -> str:
    sections = build_role_audit_sections(cards)
    lines = [
        "# Role Audit Report",
        "",
        f"Loaded {len(cards)} tagged cards.",
        "",
    ]
    for section in ROLE_AUDIT_SECTIONS:
        section_cards = sections[section]
        lines.extend([f"## {section}", "", f"Count: {len(section_cards)}", ""])
        if not section_cards:
            lines.extend(["No cards found.", ""])
            continue
        for card in section_cards:
            extra_lines = []
            if section == "Contextual / Restricted Mana":
                extra_lines.extend(_mana_extra_lines(card))
            elif section == "Basic Landcyclers":
                extra_lines.extend(_basic_landcycler_extra_lines(card))
            elif section == "Suspicious / Needs Review":
                extra_lines.append(f"audit_reasons: {_markdown_text(card.get('audit_reasons'))}")
                extra_lines.extend(_mana_extra_lines(card))
            elif section == "Known Context / Future Tags":
                extra_lines.append(f"note: {_markdown_text(card.get('known_context_note'))}")
            lines.extend(_card_audit_block(card, extra_lines=extra_lines))
            lines.append("")
    return "\n".join(lines).rstrip() + "\n"


def export_role_audit_report(
    input_path=DEFAULT_TAGGED_CARDS_PATH,
    output_path=DEFAULT_ROLE_AUDIT_REPORT_PATH,
    print_summary=True,
) -> dict:
    cards = load_combined_cards(input_path)
    report = render_role_audit_report(cards)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(report, encoding="utf-8")
    sections = build_role_audit_sections(cards)
    summary = {
        "loaded_cards": len(cards),
        "output_path": str(output_path).replace("\\", "/"),
        "sections": {section: len(sections[section]) for section in ROLE_AUDIT_SECTIONS},
    }
    if print_summary:
        print(f"Loaded {summary['loaded_cards']} tagged cards")
        print(f"Wrote {summary['output_path']}")
        print("Sections:")
        for section in ROLE_AUDIT_SECTIONS:
            print(f"- {section}: {summary['sections'][section]}")
    return summary
def load_combined_cards(path=DEFAULT_OUTPUT_PATH) -> list:
    with open(path, encoding="utf-8") as json_file:
        return json.load(json_file)


def find_combined_card(cards: list, query: str):
    normalized_query = normalize_card_name(query)
    for card in cards:
        if card.get("normalized_name") == normalized_query or normalize_card_name(card.get("name")) == normalized_query:
            return card
    return None


def print_card_lookup(card: dict) -> None:
    if card is None:
        print("Card not found")
        return

    fields = [
        ("name", "name"),
        ("display_cost", "display_cost"),
        ("mana_value", "mana_value"),
        ("type_line", "type_line"),
        ("colors", "colors"),
        ("rarity", "rarity"),
        ("GIH WR", "GIH WR"),
        ("# GIH", "# GIH"),
        ("OH WR", "OH WR"),
        ("IIH", "IIH"),
        ("oracle_text", "oracle_text"),
    ]
    if "role_tags" in card:
        fields.append(("role_tags", "role_tags"))
    if "role_details" in card:
        fields.append(("role_details", "role_details"))
    if "opening_hand_relevance" in card:
        fields.append(("opening_hand_relevance", "opening_hand_relevance"))
    for label, key in fields:
        value = card.get(key)
        if isinstance(value, list):
            value = ", ".join(value)
        elif isinstance(value, dict):
            value = json.dumps(value, sort_keys=True)
        print(f"{label}: {value}")


def lookup_card(query: str, combined_path=DEFAULT_OUTPUT_PATH) -> dict:
    lookup_path = Path(combined_path)
    if lookup_path == DEFAULT_OUTPUT_PATH and DEFAULT_TAGGED_CARDS_PATH.exists():
        lookup_path = DEFAULT_TAGGED_CARDS_PATH
    cards = load_combined_cards(lookup_path)
    card = find_combined_card(cards, query)
    print_card_lookup(card)
    return card

def audit_combined_data(stats_path=DEFAULT_STATS_PATH, metadata_path=DEFAULT_PROCESSED_CARDS_PATH) -> dict:
    stats_rows = load_card_stats(stats_path)
    metadata_rows = load_card_metadata(metadata_path)
    joined = join_card_data(stats_rows, metadata_rows)
    audit = build_combined_data_audit(stats_rows, metadata_rows, joined)
    print_combined_data_audit(audit)
    return {"joined": joined, "audit": audit}

def parse_args(args=None):
    parser = argparse.ArgumentParser(description="Local mulligan-coach data importer utilities")
    parser.add_argument("--fetch-scryfall", metavar="SET_CODE", help="Fetch Scryfall metadata for a set code, e.g. msh")
    parser.add_argument("--metadata-output", default=str(DEFAULT_METADATA_PATH), help="Path for fetched Scryfall metadata JSON")
    parser.add_argument("--process-metadata", action="store_true", help="Process Scryfall metadata into app-friendly card records")
    parser.add_argument("--combine-card-data", action="store_true", help="Join 17Lands stats with processed metadata")
    parser.add_argument("--audit-combined-data", action="store_true", help="Audit 17Lands and processed metadata join quality")
    parser.add_argument("--lookup-card", metavar="CARD_NAME", help="Look up a card in the combined card database")
    parser.add_argument("--tag-card-roles", action="store_true", help="Tag combined cards with conservative role labels")
    parser.add_argument("--export-tagged-csv", action="store_true", help="Export tagged card data to a human-friendly CSV")
    parser.add_argument("--export-role-audit", action="store_true", help="Export a markdown audit report for tagged card roles")
    parser.add_argument("--tagged-output", default=str(DEFAULT_TAGGED_CARDS_PATH), help="Path for role-tagged card database JSON")
    parser.add_argument("--tagged-wide-csv-output", default=str(DEFAULT_TAGGED_WIDE_CSV_PATH), help="Path for tagged wide CSV export")
    parser.add_argument("--tagged-by-tag-csv-output", default=str(DEFAULT_TAGGED_BY_TAG_CSV_PATH), help="Path for tagged by-tag CSV export")
    parser.add_argument("--role-audit-output", default=str(DEFAULT_ROLE_AUDIT_REPORT_PATH), help="Path for tagged role audit markdown report")
    parser.add_argument("--stats-input", default=str(DEFAULT_STATS_PATH), help="Path to 17Lands card stats CSV")
    parser.add_argument("--processed-output", default=str(DEFAULT_PROCESSED_CARDS_PATH), help="Path for processed card metadata JSON")
    parser.add_argument("--combined-output", default=str(DEFAULT_OUTPUT_PATH), help="Path for combined card database JSON")
    return parser.parse_args(args)


def _configure_stdout() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def main(args=None) -> int:
    _configure_stdout()
    parsed = parse_args(args)
    if parsed.fetch_scryfall:
        import_scryfall_metadata(parsed.fetch_scryfall, output_path=Path(parsed.metadata_output))
    elif parsed.process_metadata:
        process_metadata_file(input_path=Path(parsed.metadata_output), output_path=Path(parsed.processed_output))
    elif parsed.combine_card_data:
        combine_card_data(stats_path=Path(parsed.stats_input), metadata_path=Path(parsed.processed_output), output_path=Path(parsed.combined_output))
    elif parsed.audit_combined_data:
        audit_combined_data(stats_path=Path(parsed.stats_input), metadata_path=Path(parsed.processed_output))
    elif parsed.lookup_card:
        lookup_card(parsed.lookup_card, combined_path=Path(parsed.combined_output))
    elif parsed.tag_card_roles:
        tag_card_roles_file(input_path=Path(parsed.combined_output), output_path=Path(parsed.tagged_output))
    elif parsed.export_tagged_csv:
        export_tagged_cards_csv(input_path=Path(parsed.tagged_output), wide_output_path=Path(parsed.tagged_wide_csv_output), by_tag_output_path=Path(parsed.tagged_by_tag_csv_output))
    elif parsed.export_role_audit:
        export_role_audit_report(input_path=Path(parsed.tagged_output), output_path=Path(parsed.role_audit_output))
    else:
        summarize_card_stats()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
