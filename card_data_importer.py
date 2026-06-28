import csv
import json
import re
import unicodedata
from pathlib import Path

DEFAULT_STATS_PATH = Path("data/card_stats.csv")
DEFAULT_METADATA_PATH = Path("data/card_metadata.json")
DEFAULT_OUTPUT_PATH = Path("data/combined_cards.json")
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


if __name__ == "__main__":
    summarize_card_stats()
