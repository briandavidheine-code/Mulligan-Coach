import argparse
import json
import os
import re
from itertools import combinations
from pathlib import Path

from skills.parse_deck import normalize_card_name, strip_arena_suffix


COLORS = ["W", "U", "B", "R", "G"]
BASIC_LANDS = {
    "plains": ("Plains", "W"),
    "island": ("Island", "U"),
    "swamp": ("Swamp", "B"),
    "mountain": ("Mountain", "R"),
    "forest": ("Forest", "G"),
}
COLOR_LABELS = {
    "W": "White",
    "U": "Blue",
    "B": "Black",
    "R": "Red",
    "G": "Green",
    "colorless": "Colorless",
    "multicolor": "Multicolor",
}
SUMMARY_ORDER = COLORS + ["colorless", "multicolor"]
GIH_LOW_SAMPLE_WARNING = 1000
REPORT_PATH = Path("data/sealed_pool_report.md")


def parse_pool_file(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"Pool file not found at: {file_path}")

    cards = []
    ignored_lines = []
    with open(file_path, "r", encoding="utf-8") as pool_file:
        for raw_line in pool_file:
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            if not _line_is_counted_card(line):
                ignored_lines.append(line)
                continue

            qty_text, card_name = line.split(" ", 1)
            cleaned_name = strip_arena_suffix(card_name)
            cards.extend([cleaned_name] * int(qty_text))

    return cards, ignored_lines


def _line_is_counted_card(line):
    parts = line.split(" ", 1)
    return len(parts) == 2 and parts[0].isdigit() and bool(parts[1].strip())


def canonical_card_key(card_name):
    return " ".join(re.sub(r"[^a-z0-9]+", " ", card_name.lower()).split())

def load_card_database(primary_path="data/tagged_cards.json", fallback_path="data/combined_cards.json"):
    database = {}
    for path in [fallback_path, primary_path]:
        if not path or not os.path.exists(path):
            continue
        with open(path, encoding="utf-8") as json_file:
            for card in json.load(json_file):
                name = card.get("name")
                if name:
                    database[normalize_card_name(name)] = card
                    database[canonical_card_key(name)] = card
                normalized_name = card.get("normalized_name")
                if normalized_name:
                    database[normalized_name] = card
    return database


def analyze_pool(card_names, card_database):
    entries = [_build_pool_entry(name, card_database) for name in card_names]
    nonlands = [entry for entry in entries if not entry["is_land"]]
    lands = [entry for entry in entries if entry["is_land"]]
    color_summary = build_color_summary(nonlands)
    pair_density = build_color_pair_density(nonlands)
    splash_candidates = find_splash_candidates(nonlands)
    warnings = build_warnings(entries, color_summary)

    return {
        "entries": entries,
        "pool_summary": {
            "total_nonland_cards": len(nonlands),
            "land_count": len(lands),
            "colors_represented": sorted({color for entry in nonlands for color in entry["colors"]}, key=COLORS.index),
            "cards_missing_metadata": [entry["name"] for entry in entries if entry["missing_metadata"]],
            "cards_missing_gih_wr": [entry["name"] for entry in nonlands if entry["gih_wr"] is None],
        },
        "color_summary": color_summary,
        "top_cards_by_color": build_top_cards_by_color(nonlands),
        "color_pair_density": pair_density,
        "splash_candidates": splash_candidates,
        "warnings": warnings,
    }


def _build_pool_entry(name, card_database):
    normalized = normalize_card_name(name)
    if normalized in BASIC_LANDS:
        basic_name, color = BASIC_LANDS[normalized]
        return {
            "name": basic_name,
            "card": None,
            "missing_metadata": False,
            "is_land": True,
            "colors": [color],
            "color_group": color,
            "color_requirements": {},
            "mana_value": 0,
            "cost": "Land",
            "type_line": f"Basic Land - {basic_name}",
            "gih_wr": None,
            "gih_count": None,
            "oh_wr": None,
            "role_tags": ["land"],
        }

    card = card_database.get(normalized) or card_database.get(canonical_card_key(name))
    if card is None:
        return {
            "name": name,
            "card": None,
            "missing_metadata": True,
            "is_land": False,
            "colors": [],
            "color_group": "colorless",
            "color_requirements": {},
            "mana_value": 0,
            "cost": "?",
            "type_line": "Unknown",
            "gih_wr": None,
            "gih_count": None,
            "oh_wr": None,
            "role_tags": [],
        }

    colors = list(card.get("colors") or [])
    type_line = card.get("type_line") or card.get("card_type") or "Unknown"
    is_land = bool(card.get("is_land")) or "land" in type_line.lower()
    return {
        "name": card.get("name", name),
        "card": card,
        "missing_metadata": False,
        "is_land": is_land,
        "colors": colors,
        "color_group": classify_color_group(colors),
        "color_requirements": parse_color_requirements(card.get("mana_cost", ""), colors),
        "mana_value": float(card.get("mana_value") or card.get("cmc") or 0),
        "cost": card.get("display_cost") or card.get("mana_cost") or ("Land" if is_land else "?"),
        "type_line": type_line,
        "gih_wr": to_float(card.get("GIH WR")),
        "gih_count": to_int(card.get("# GIH")),
        "oh_wr": to_float(card.get("OH WR")),
        "role_tags": list(card.get("role_tags") or []),
    }


def classify_color_group(colors):
    if len(colors) == 0:
        return "colorless"
    if len(colors) == 1:
        return colors[0]
    return "multicolor"


def parse_color_requirements(mana_cost, colors):
    requirements = {}
    for color in COLORS:
        count = str(mana_cost or "").count(color)
        if count:
            requirements[color] = count
    if not requirements:
        requirements = {color: 1 for color in colors}
    return requirements


def to_float(value):
    if value in (None, ""):
        return None
    if isinstance(value, str):
        value = value.strip().rstrip("%")
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def to_int(value):
    if value in (None, ""):
        return None
    try:
        return int(float(str(value).replace(",", "")))
    except (TypeError, ValueError):
        return None


def build_color_summary(entries):
    summary = {}
    for group in SUMMARY_ORDER:
        group_entries = [entry for entry in entries if entry["color_group"] == group]
        with_gih = [entry for entry in group_entries if entry["gih_wr"] is not None]
        top_five = sorted(with_gih, key=lambda entry: entry["gih_wr"], reverse=True)[:5]
        summary[group] = {
            "card_count": len(group_entries),
            "with_gih_wr": len(with_gih),
            "average_gih_wr": average([entry["gih_wr"] for entry in with_gih]),
            "top_5_average_gih_wr": average([entry["gih_wr"] for entry in top_five]),
            "premium_count": sum(1 for entry in with_gih if classify_gih(entry["gih_wr"]) == "premium"),
            "strong_count": sum(1 for entry in with_gih if classify_gih(entry["gih_wr"]) == "strong"),
            "playable_count": sum(1 for entry in with_gih if classify_gih(entry["gih_wr"]) == "playable"),
            "filler_count": sum(1 for entry in with_gih if classify_gih(entry["gih_wr"]) == "filler"),
            "weak_count": sum(1 for entry in with_gih if classify_gih(entry["gih_wr"]) == "weak"),
        }
    return summary


def classify_gih(gih_wr):
    if gih_wr >= 62.0:
        return "premium"
    if gih_wr >= 58.0:
        return "strong"
    if gih_wr >= 54.0:
        return "playable"
    if gih_wr >= 50.0:
        return "filler"
    return "weak"


def average(values):
    clean_values = [value for value in values if value is not None]
    if not clean_values:
        return None
    return sum(clean_values) / len(clean_values)


def build_top_cards_by_color(entries):
    top_cards = {}
    for group in SUMMARY_ORDER:
        group_entries = [entry for entry in entries if entry["color_group"] == group and entry["gih_wr"] is not None]
        top_cards[group] = sorted(group_entries, key=lambda entry: entry["gih_wr"], reverse=True)[:10]
    return top_cards


def build_color_pair_density(entries):
    pair_rows = []
    for color_a, color_b in combinations(COLORS, 2):
        pair_colors = {color_a, color_b}
        pair_entries = [entry for entry in entries if _entry_belongs_to_pair(entry, pair_colors)]
        with_gih = [entry for entry in pair_entries if entry["gih_wr"] is not None]
        top_eight = sorted(with_gih, key=lambda entry: entry["gih_wr"], reverse=True)[:8]
        row = {
            "pair": color_a + color_b,
            "combined_playable_count": sum(1 for entry in with_gih if entry["gih_wr"] >= 54.0),
            "combined_strong_premium_count": sum(1 for entry in with_gih if entry["gih_wr"] >= 58.0),
            "average_gih_wr": average([entry["gih_wr"] for entry in with_gih]),
            "top_8_average_gih_wr": average([entry["gih_wr"] for entry in top_eight]),
        }
        pair_rows.append(row)

    ranked = sorted(
        pair_rows,
        key=lambda row: (
            row["combined_strong_premium_count"],
            row["combined_playable_count"],
            row["top_8_average_gih_wr"] or -1,
            row["average_gih_wr"] or -1,
        ),
        reverse=True,
    )
    for rank, row in enumerate(ranked, start=1):
        row["simple_rank"] = rank
    return ranked


def _entry_belongs_to_pair(entry, pair_colors):
    colors = set(entry["colors"])
    if not colors:
        return True
    return colors.issubset(pair_colors)


def find_splash_candidates(entries):
    candidates = [
        entry for entry in entries
        if entry["gih_wr"] is not None
        and entry["gih_wr"] >= 60.0
        and (entry["gih_count"] is None or entry["gih_count"] >= 1000)
        and (len(entry["colors"]) != 1 or len(entry["color_requirements"]) >= 1)
    ]
    return sorted(candidates, key=lambda entry: (entry["gih_wr"], entry["gih_count"] or 0), reverse=True)


def build_warnings(entries, color_summary):
    warnings = []
    for group, summary in color_summary.items():
        label = COLOR_LABELS[group]
        if summary["top_5_average_gih_wr"] is not None and summary["top_5_average_gih_wr"] >= 58.0 and summary["card_count"] < 6:
            warnings.append(f"{label}: high top-end but low playable count/card depth.")
        if summary["card_count"] >= 8 and summary["average_gih_wr"] is not None and summary["average_gih_wr"] < 53.0:
            warnings.append(f"{label}: many cards but low average quality.")

    low_sample = [
        entry for entry in entries
        if entry["gih_wr"] is not None and entry["gih_count"] is not None and entry["gih_count"] < GIH_LOW_SAMPLE_WARNING
    ]
    if low_sample:
        names = ", ".join(f"{entry['name']} (#{entry['gih_count']})" for entry in low_sample[:12])
        warnings.append(f"Cards with GIH WR but low # GIH: {names}")

    missing_metadata = [entry["name"] for entry in entries if entry["missing_metadata"]]
    if missing_metadata:
        warnings.append("Cards missing metadata/stats: " + ", ".join(sorted(set(missing_metadata))))

    missing_stats = [entry["name"] for entry in entries if not entry["missing_metadata"] and not entry["is_land"] and entry["gih_wr"] is None]
    if missing_stats:
        warnings.append("Cards missing GIH WR: " + ", ".join(sorted(set(missing_stats))))

    return warnings


def render_report(analysis, markdown=False):
    lines = []
    heading = "##" if markdown else ""
    subheading = "###" if markdown else ""

    def add_title(text):
        lines.append(f"{heading} {text}".strip())

    def add_subtitle(text):
        lines.append("")
        lines.append(f"{subheading} {text}".strip())

    summary = analysis["pool_summary"]
    add_title("Sealed Pool Quality Report")
    add_subtitle("Interpretation")
    for line in build_interpretation_lines(analysis):
        lines.append(f"- {line}")

    add_subtitle("Pool Summary")
    lines.append(f"- Total nonland cards: {summary['total_nonland_cards']}")
    lines.append(f"- Land count: {summary['land_count']}")
    lines.append(f"- Colors represented: {format_colors(summary['colors_represented'])}")
    lines.append(f"- Cards missing metadata: {len(summary['cards_missing_metadata'])}")
    lines.append(f"- Cards missing GIH WR: {len(summary['cards_missing_gih_wr'])}")

    add_subtitle("Color Quality Summary")
    for group in SUMMARY_ORDER:
        item = analysis["color_summary"][group]
        lines.append("")
        lines.append(COLOR_LABELS[group])
        lines.append(
            f"  Cards: {item['card_count']} | Avg GIH: {format_number(item['average_gih_wr'])} | "
            f"Top 5 Avg: {format_number(item['top_5_average_gih_wr'])}"
        )
        lines.append(
            f"  Quality: {item['premium_count']} premium / {item['strong_count']} strong / "
            f"{item['playable_count']} playable / {item['filler_count']} filler / {item['weak_count']} weak"
        )
        lines.append(f"  Read: {build_color_quality_read(item)}")

    add_subtitle("Top Cards by Color")
    for group in SUMMARY_ORDER:
        lines.append("")
        lines.append(f"{COLOR_LABELS[group]}:")
        cards = analysis["top_cards_by_color"][group]
        if not cards:
            lines.append("- None")
            continue
        for display_entry in collapse_duplicate_cards(cards)[:5]:
            entry = display_entry["entry"]
            role_text = ", ".join(entry["role_tags"]) if entry["role_tags"] else "-"
            lines.append(
                f"- {format_quantity_name(entry['name'], display_entry['quantity'])} | {entry['cost']} | {entry['type_line']} | "
                f"GIH WR {format_number(entry['gih_wr'])} | # GIH {format_int(entry['gih_count'])} | "
                f"OH WR {format_number(entry['oh_wr'])} | roles: {role_text}"
            )

    add_subtitle("Base Color Pair Density")
    lines.append("Note: pair density includes colorless cards and cards whose colors fit inside the pair. Multicolor/hybrid cards are included only for pairs that contain all of their colors; off-pair multicolor/hybrid cards are excluded.")
    lines.append("| Rank | Pair | Playable | Strong+Premium | Avg GIH WR | Top 8 Avg |")
    lines.append("| ---: | --- | ---: | ---: | ---: | ---: |")
    for row in analysis["color_pair_density"]:
        lines.append(
            f"| {row['simple_rank']} | {row['pair']} | {row['combined_playable_count']} | "
            f"{row['combined_strong_premium_count']} | {format_number(row['average_gih_wr'])} | "
            f"{format_number(row['top_8_average_gih_wr'])} |"
        )

    add_subtitle("High-Impact / Splashable Cards")
    if not analysis["splash_candidates"]:
        lines.append("- None")
    for entry in analysis["splash_candidates"]:
        lines.append(
            f"- {entry['name']} | {entry['cost']} | requirements {format_requirements(entry['color_requirements'])} | "
            f"MV {format_number(entry['mana_value'])} | {entry['type_line']} | "
            f"GIH WR {format_number(entry['gih_wr'])} | # GIH {format_int(entry['gih_count'])}"
        )

    add_subtitle("Warnings")
    if not analysis["warnings"]:
        lines.append("- None")
    for warning in analysis["warnings"]:
        lines.append(f"- {warning}")

    return "\n".join(lines).strip() + "\n"


def build_interpretation_lines(analysis):
    summary = analysis["pool_summary"]
    pair_rows = analysis["color_pair_density"]
    top_pair = pair_rows[0] if pair_rows else None
    strongest_colors = sorted(
        ((group, analysis["color_summary"][group]) for group in COLORS),
        key=lambda item: (
            item[1]["premium_count"] + item[1]["strong_count"],
            item[1]["playable_count"],
            item[1]["top_5_average_gih_wr"] or -1,
            item[1]["average_gih_wr"] or -1,
            item[0],
        ),
        reverse=True,
    )[:2]
    color_text = ", ".join(COLOR_LABELS[group] for group, _summary in strongest_colors if _summary["card_count"] > 0)

    lines = []
    if top_pair:
        lines.append(
            f"Best base pair by current density ranking: {top_pair['pair']} "
            f"({top_pair['combined_playable_count']} playable, "
            f"{top_pair['combined_strong_premium_count']} strong/premium)."
        )
    if color_text:
        lines.append(f"Deepest individual color signals: {color_text}.")
    lines.append(
        f"Metadata coverage: {len(summary['cards_missing_metadata'])} missing metadata, "
        f"{len(summary['cards_missing_gih_wr'])} missing GIH WR."
    )
    lines.append("This is a quality and density read only; it does not build or optimize a 40-card deck.")
    return lines


def collapse_duplicate_cards(cards):
    collapsed = []
    by_name = {}
    for entry in cards:
        name = entry["name"]
        if name in by_name:
            by_name[name]["quantity"] += 1
            continue
        display_entry = {"entry": entry, "quantity": 1}
        by_name[name] = display_entry
        collapsed.append(display_entry)
    return collapsed


def format_quantity_name(name, quantity):
    if quantity <= 1:
        return name
    return f"{quantity}x {name}"

def build_color_quality_read(summary):
    card_count = summary["card_count"]
    with_gih = summary["with_gih_wr"]
    avg_gih = summary["average_gih_wr"]
    top_five_avg = summary["top_5_average_gih_wr"]
    strong_or_better = summary["premium_count"] + summary["strong_count"]
    playable_or_better = strong_or_better + summary["playable_count"]

    if card_count == 0:
        return "No cards in this group."
    if with_gih == 0:
        return "No GIH WR data available."
    if card_count >= 10 and avg_gih is not None and avg_gih >= 56.0 and top_five_avg is not None and top_five_avg >= 58.0:
        return "Deep, high-quality base color."
    if card_count >= 10 and playable_or_better >= 8:
        return "Deep color with solid playable density."
    if top_five_avg is not None and top_five_avg >= 58.0 and card_count < 6:
        return "High top-end, but shallow depth."
    if card_count >= 8 and avg_gih is not None and avg_gih < 53.0:
        return "Deep, but average quality is low."
    if strong_or_better >= 3:
        return "Several strong cards, but depth matters."
    if playable_or_better >= 5:
        return "Playable depth, limited premium pull."
    return "Limited pull from current quality stats."

def format_colors(colors):
    return ", ".join(colors) if colors else "None"


def format_number(value):
    if value is None:
        return "n/a"
    return f"{value:.1f}"


def format_int(value):
    if value is None:
        return "n/a"
    return str(value)


def format_requirements(requirements):
    if not requirements:
        return "colorless"
    return " ".join(f"{color}{count}" for color, count in sorted(requirements.items()))


def write_markdown_report(analysis, output_path=REPORT_PATH):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_report(analysis, markdown=True), encoding="utf-8")
    return output_path


def run_analysis(pool_file, report_path=REPORT_PATH):
    card_names, ignored_lines = parse_pool_file(pool_file)
    database = load_card_database()
    analysis = analyze_pool(card_names, database)
    analysis["ignored_lines"] = ignored_lines
    written_path = write_markdown_report(analysis, report_path)
    return analysis, written_path


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Analyze sealed pool color quality and density.")
    parser.add_argument("--pool-file", default="data/current_pool.txt", help="Arena/sealeddeck-style pool export.")
    parser.add_argument("--report-file", default=str(REPORT_PATH), help="Markdown report output path.")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    analysis, report_path = run_analysis(args.pool_file, args.report_file)
    print(render_report(analysis, markdown=False))
    print(f"Markdown report written to: {report_path}")


if __name__ == "__main__":
    main()






