import argparse
import sys
from collections import Counter
from skills.parse_deck import parse_decklist, get_card_metadata, UnknownCardMetadataError
from skills.evaluate_hand import evaluate_opening_hand, build_hand_math_report
from skills.probability import calculate_hand_percentile


def display_welcome():
    """Prints a welcome header for the Mulligan Coach application."""
    print("=" * 60)
    print("               MULLIGAN COACH - MTG LIMITED (V3)")
    print("=" * 60)
    print("Welcome! This tool evaluates MTG Limited opening hands (40-card decks)")
    print("using live draws, hand-size baselines, colors, curve, and early plays.\n")


def display_deck(deck: list, decklist_path: str = None):
    """Summarizes the parsed deck structure for the user."""
    counts = {}
    for card in deck:
        counts[card] = counts.get(card, 0) + 1

    source = f" from {decklist_path}" if decklist_path else ""
    print(f"Loaded decklist{source} ({len(deck)} cards total):")

    lands = []
    spells = []
    for card, qty in counts.items():
        meta = get_card_metadata(card)
        if meta["is_land"]:
            lands.append((card, qty))
        else:
            spells.append((card, qty))

    print("  Lands:")
    for card, qty in sorted(lands):
        print(f"    - {qty}x {card}")
    print("  Spells:")
    for card, qty in sorted(spells):
        print(f"    - {qty}x {card}")
    print()


def format_mana_cost(meta: dict) -> str:
    """Builds a simple mana cost string from mana value and colored pip metadata."""
    if meta.get("display_cost") and meta.get("display_cost") != "Land":
        return meta["display_cost"]
    color_reqs = meta.get("color_requirements", {})
    colored_pips = sum(color_reqs.values())
    generic = max(0, meta["mana_value"] - colored_pips)
    cost = str(generic) if generic > 0 else ""
    for color in "WUBRG":
        cost += color * color_reqs.get(color, 0)
    return cost or "0"


def parse_play_draw_prefix(user_input: str) -> tuple:
    """Returns (play_draw, remaining_input), where play_draw is play, draw, or None."""
    stripped = user_input.strip()
    if not stripped:
        return None, stripped

    prefix = stripped[0].lower()
    if prefix not in ["p", "d"]:
        return None, stripped

    if len(stripped) > 1 and not (stripped[1].isspace() or stripped[1] == ":"):
        return None, stripped

    remaining = stripped[1:].lstrip()
    if remaining.startswith(":"):
        remaining = remaining[1:].lstrip()

    return ("play" if prefix == "p" else "draw"), remaining

def parse_hand_selection(deck: list, user_input: str) -> tuple:
    """Parses one hand string using the same number/name syntax as interactive input."""
    unique_cards = sorted(list(set(deck)))
    play_draw, remaining_input = parse_play_draw_prefix(user_input)

    if not remaining_input:
        raise ValueError("Input cannot be empty.")

    parts = [p.strip() for p in remaining_input.split(",")]
    selected_cards = []
    invalid_inputs = []

    for part in parts:
        if not part:
            continue
        if part.isdigit():
            idx = int(part) - 1
            if 0 <= idx < len(unique_cards):
                selected_cards.append(unique_cards[idx])
            else:
                invalid_inputs.append(part)
        else:
            matched = None
            for card in unique_cards:
                if card.lower() == part.lower():
                    matched = card
                    break
            if matched:
                selected_cards.append(matched)
            else:
                invalid_inputs.append(part)

    if invalid_inputs:
        raise ValueError(f"Unknown card(s) or number(s): {', '.join(invalid_inputs)}")

    if len(selected_cards) != 7:
        raise ValueError(f"You selected {len(selected_cards)} cards. An opening hand must be exactly 7 cards.")

    deck_counts = {}
    for card in deck:
        deck_counts[card] = deck_counts.get(card, 0) + 1

    hand_counts = {}
    for card in selected_cards:
        hand_counts[card] = hand_counts.get(card, 0) + 1

    insufficient = []
    for card, qty in hand_counts.items():
        if qty > deck_counts.get(card, 0):
            insufficient.append(f"{card} (selected {qty}, but deck only has {deck_counts.get(card, 0)})")

    if insufficient:
        details = "; ".join(insufficient)
        raise ValueError(f"Your hand contains more copies of a card than are in the deck: {details}")

    return selected_cards, play_draw

def get_hand_from_user(deck: list, return_play_draw: bool = False):
    """
    Prompts the user to enter a 7-card opening hand.
    Supports either typing card names or entering numbers corresponding to unique cards.
    Validates the input contains exactly 7 cards.
    """
    unique_cards = sorted(list(set(deck)))

    print("Available cards in this deck:")
    for idx, card in enumerate(unique_cards, 1):
        meta = get_card_metadata(card)
        card_type = meta["card_type"]
        info_str = f"Cost: {format_mana_cost(meta)}" if not meta["is_land"] else "Land"
        print(f"  [{idx}] {card} ({card_type} - {info_str})")
    print()

    while True:
        try:
            print("Enter your 7-card opening hand.")
            print("You can type the card names or numbers separated by commas.")
            print("Optional: start with p or d for on the play/on the draw, e.g. p: 1, 2, 3, 4, 5, 6, 7")
            print("Example: 1, 1, 1, 3, 5, 6, 7  OR  Forest, Forest, Forest, Llanowar Elves, Shock, Goblin Piker, Centaur Courser")
            user_input = input(">> ").strip()
            play_draw, user_input = parse_play_draw_prefix(user_input)

            if not user_input:
                print("Input cannot be empty. Please try again.\n")
                continue

            parts = [p.strip() for p in user_input.split(",")]

            selected_cards = []
            invalid_inputs = []

            for part in parts:
                if not part:
                    continue
                if part.isdigit():
                    idx = int(part) - 1
                    if 0 <= idx < len(unique_cards):
                        selected_cards.append(unique_cards[idx])
                    else:
                        invalid_inputs.append(part)
                else:
                    matched = None
                    for card in unique_cards:
                        if card.lower() == part.lower():
                            matched = card
                            break
                    if matched:
                        selected_cards.append(matched)
                    else:
                        invalid_inputs.append(part)

            if invalid_inputs:
                print(f"Error: Unknown card(s) or number(s): {', '.join(invalid_inputs)}")
                print("Please select from the available cards listed above.\n")
                continue

            if len(selected_cards) != 7:
                print(f"Error: You selected {len(selected_cards)} cards. An opening hand must be exactly 7 cards.\n")
                continue

            deck_counts = {}
            for card in deck:
                deck_counts[card] = deck_counts.get(card, 0) + 1

            hand_counts = {}
            for card in selected_cards:
                hand_counts[card] = hand_counts.get(card, 0) + 1

            insufficient = []
            for card, qty in hand_counts.items():
                if qty > deck_counts.get(card, 0):
                    insufficient.append(f"{card} (selected {qty}, but deck only has {deck_counts.get(card, 0)})")

            if insufficient:
                print(f"Error: Your hand contains more copies of a card than are in the deck:")
                for item in insufficient:
                    print(f"  - {item}")
                print("Please enter a valid hand from the deck.\n")
                continue

            return (selected_cards, play_draw) if return_play_draw else selected_cards

        except (KeyboardInterrupt, EOFError):
            print("\nExiting Mulligan Coach. Goodbye!")
            sys.exit(0)


def format_card_count(name: str, qty: int) -> str:
    return f"{qty}x {name}" if qty > 1 else name


def format_colors(colors: set) -> str:
    return ", ".join(sorted(colors)) if colors else "None"


def find_modifier_improvements(report: dict) -> set:
    """Return card names whose modifier-adjusted access is better than color-aware access."""
    base_access_by_name = {spell["name"]: spell for spell in report["color_aware_chances"]}
    improved = set()
    for spell in report["modifier_adjusted_chances"]:
        base_spell = base_access_by_name.get(spell["name"])
        if base_spell and (
            spell["chance_enough_lands_by_curve_turn_on_play"] > base_spell["chance_enough_lands_by_curve_turn_on_play"] or
            spell["chance_enough_lands_by_curve_turn_on_draw"] > base_spell["chance_enough_lands_by_curve_turn_on_draw"] or
            spell["chance_required_color_by_curve_turn_on_play"] > base_spell["chance_required_color_by_curve_turn_on_play"] or
            spell["chance_required_color_by_curve_turn_on_draw"] > base_spell["chance_required_color_by_curve_turn_on_draw"] or
            spell["chance_color_and_land_access_by_curve_turn_on_play"] > base_spell["chance_color_and_land_access_by_curve_turn_on_play"] or
            spell["chance_color_and_land_access_by_curve_turn_on_draw"] > base_spell["chance_color_and_land_access_by_curve_turn_on_draw"]
        ):
            improved.add(spell["name"])
    return improved


def print_selected_hand(hand: list):
    print("Selected hand:")
    for card, qty in sorted(Counter(hand).items()):
        print(f"  - {format_card_count(card, qty)}")


def print_modifier_summary(report: dict):
    if not report["mana_modifiers"]:
        print("- None")
        return

    seen = set()
    for mod in report["mana_modifiers"]:
        if mod["name"] in seen:
            continue
        seen.add(mod["name"])
        status = next((c for c in mod["categories"] if c.startswith("active") or c.startswith("inactive")), "inactive")
        if mod["name"] == "Llanowar Elves" and status == "inactive: missing required color":
            print("- Llanowar Elves inactive: missing green")
        else:
            print(f"- {mod['name']} {status}")


def format_compact_probabilities(play_value, draw_value, play_draw: str = None) -> str:
    if play_draw == "play":
        return f"{play_value}% play"
    if play_draw == "draw":
        return f"{draw_value}% draw"
    return f"{play_value}% play / {draw_value}% draw"

def get_basic_landcycling_cost(card_name: str):
    meta = get_card_metadata(card_name)
    if "basic_landcycler" not in meta.get("role_tags", []):
        return None
    details = meta.get("role_details", {}).get("basic_landcycling", {})
    cost = details.get("cost")
    return int(cost) if cost is not None else None


def get_reachable_basic_landcyclers(hand: list) -> set:
    hand_lands = sum(1 for card in hand if get_card_metadata(card)["is_land"])
    reachable = set()
    for card in hand:
        cost = get_basic_landcycling_cost(card)
        if cost is not None and hand_lands >= cost:
            reachable.add(card)
    return reachable


def print_card_role_notes(hand: list) -> bool:
    printed = False
    seen = set()
    for card in hand:
        if card in seen:
            continue
        seen.add(card)
        cost = get_basic_landcycling_cost(card)
        if cost is None:
            continue
        if not printed:
            print("\nCard Role Notes:")
            printed = True
        print(f"- {card} has Basic landcycling {{{cost}}}; if you can reach {cost} mana, it can find a basic land instead of needing to be cast as a {get_card_metadata(card)['mana_value']}-drop.")
    return printed

def format_live_draw_line(live_draws: dict, play_draw: str = None) -> str:
    if live_draws.get("required") is False:
        return live_draws.get("summary") or "Not required - this hand is already functional."

    count = live_draws.get("count", 0)
    noun = "draw" if count == 1 else "draws"
    hit = live_draws.get("hit_rate_by_turn_3", {"play": 0, "draw": 0})
    if play_draw == "play":
        odds = f"{hit['play']}% on the play"
    elif play_draw == "draw":
        odds = f"{hit['draw']}% on the draw"
    else:
        odds = f"{hit['play']}% play / {hit['draw']}% draw"
    return f"{count} meaningful repair/improvement {noun} by Turn 3 ({odds})"

def format_critical_hit_lines(critical_hit: dict) -> list:
    if not critical_hit:
        return []
    count = critical_hit.get("live_source_count", 0)
    source_noun = "source" if count == 1 else "sources"
    return [
        f"Critical Hit: {critical_hit['summary']}.",
        "This uses the same two-draw window as the play-by-Turn-3 calculation.",
        f"Live Draws: {count} lands/mana {source_noun} can provide the second mana source.",
    ]

def print_compact_report(report: dict, result: dict, hand: list, play_draw: str = None):
    print("\n" + "=" * 60)
    print("HAND SUMMARY")
    print("=" * 60)

    baseline = result.get("baseline_comparison")
    if baseline:
        current = baseline["current_hand_size"]
        current_baseline = baseline.get("current_baseline")
        current_text = f"{current} cards" if current != 1 else "1 card"
        if current_baseline is None:
            print(f"\nBaseline: {baseline['summary']}")
        else:
            print(f"\nBaseline: {current_text} ({current_baseline}% baseline) vs random {baseline['next_hand_size']} ({baseline['next_baseline']}% baseline).")
            print(f"Comparison: {baseline['summary']}")

    critical_hit = report.get("critical_hit")
    if critical_hit:
        for line in format_critical_hit_lines(critical_hit):
            print(line)
    else:
        live_draws = report.get("live_draws")
        if live_draws:
            print(f"Live Draws: {format_live_draw_line(live_draws, play_draw)}")
            if live_draws.get("draw_quality"):
                print(f"Draw quality: {live_draws['draw_quality']}")

    if result.get("functionality_summary"):
        print(result["functionality_summary"])
    if result.get("hit_miss_summary"):
        print(result["hit_miss_summary"])

    print("\nMana Modifiers:")
    print_modifier_summary(report)
    print_card_role_notes(hand)

    modifier_improvements = find_modifier_improvements(report)
    adjusted_access_by_name = {spell["name"]: spell for spell in report["modifier_adjusted_chances"]}
    modifier_accessible_names = {
        name for name, spell in adjusted_access_by_name.items()
        if name in modifier_improvements and
        spell["chance_color_and_land_access_by_curve_turn_on_play"] >= 100.0 and
        spell["chance_color_and_land_access_by_curve_turn_on_draw"] >= 100.0
    }

    features = result["hand_features"]
    reachable_landcyclers = get_reachable_basic_landcyclers(hand)
    print("\nMain Bottleneck:")
    if features["missing_color_spells"]:
        collapsed = [format_card_count(card, qty) for card, qty in sorted(Counter(features["missing_color_spells"]).items())]
        print(f"- Missing color access: {', '.join(collapsed)}")
    elif features["future_mana_spells"]:
        unresolved_mana_spells = [
            card for card in features["future_mana_spells"]
            if card not in modifier_accessible_names and card not in reachable_landcyclers
        ]
        if unresolved_mana_spells:
            collapsed = [format_card_count(card, qty) for card, qty in sorted(Counter(unresolved_mana_spells).items())]
            print(f"- Needs more mana: {', '.join(collapsed)}")
        else:
            print("- Early mana and color access are functional")
    elif features["earliest_castable_spell_turn"] is None:
        print("- No immediate play")
    else:
        print("- Early mana and color access are functional")

    if features["earliest_castable_spell_turn"] is None:
        print("- No immediate play")

    print("\nKey Access Problems:")
    printed = False

    for mod in report["mana_modifiers"]:
        if mod["name"] == "Llanowar Elves" and "inactive: missing required color" in mod["categories"]:
            elf_timeline = next((t for t in report["card_access_timelines"] if t["name"] == "Llanowar Elves"), None)
            if elf_timeline:
                print("- Forest access timeline for Llanowar Elves:")
                print(f"  On curve T1: {format_compact_probabilities(elf_timeline['on_curve_play'], elf_timeline['on_curve_draw'], play_draw)}")
                print(f"  +1 T2: {format_compact_probabilities(elf_timeline['plus_1_play'], elf_timeline['plus_1_draw'], play_draw)}")
                print(f"  +2 T3: {format_compact_probabilities(elf_timeline['plus_2_play'], elf_timeline['plus_2_draw'], play_draw)}")
                printed = True
            break

    color_rows = {row["name"]: row for row in report["color_aware_chances"]}
    for card, qty in sorted(Counter(features["missing_color_spells"]).items()):
        if card == "Llanowar Elves":
            continue
        row = color_rows.get(card)
        if not row:
            continue
        label = format_card_count(card, qty)
        print(f"- {label} color access issue: {format_compact_probabilities(row['chance_required_color_by_curve_turn_on_play'], row['chance_required_color_by_curve_turn_on_draw'], play_draw)} by T{row['mana_value']}")
        printed = True

    for spell_name in features["future_mana_spells"]:
        if spell_name in modifier_accessible_names or spell_name in reachable_landcyclers:
            continue
        spell_meta = get_card_metadata(spell_name)
        if spell_meta["mana_value"] >= 6:
            continue
        land_chances = report["land_drop_chances"].get(spell_meta["mana_value"])
        if land_chances:
            print(f"- {spell_name} needs land {spell_meta['mana_value']} by T{spell_meta['mana_value']}: {format_compact_probabilities(land_chances['play'], land_chances['draw'], play_draw)}")
            printed = True
    six_drop_names = []
    top_end_names = []
    for spell in features["uncastable_spells"] + features["castable_spells"]:
        if spell["mana_value"] == 6:
            six_drop_names.append(spell["name"])
        elif spell["mana_value"] >= 7:
            top_end_names.append(spell["name"])
    if six_drop_names:
        qty = len(six_drop_names)
        rows = [color_rows[name] for name in six_drop_names if name in color_rows]
        if rows:
            worst = min(rows, key=lambda r: r["chance_color_and_land_access_by_curve_turn_on_play"])
            if qty > 1:
                print(f"- {qty}x 6-drops are low access by turn 6: {format_compact_probabilities(worst['chance_color_and_land_access_by_curve_turn_on_play'], worst['chance_color_and_land_access_by_curve_turn_on_draw'], play_draw)}")
            else:
                print(f"- {six_drop_names[0]} is low access by turn 6: {format_compact_probabilities(worst['chance_color_and_land_access_by_curve_turn_on_play'], worst['chance_color_and_land_access_by_curve_turn_on_draw'], play_draw)}")
            printed = True
    for card, qty in sorted(Counter(top_end_names).items()):
        row = color_rows.get(card)
        if not row:
            continue
        target_turn = row["mana_value"]
        odds = format_compact_probabilities(
            row["chance_color_and_land_access_by_curve_turn_on_play"],
            row["chance_color_and_land_access_by_curve_turn_on_draw"],
            play_draw,
        )
        label = format_card_count(card, qty)
        verb = "are" if qty > 1 else "is"
        print(f"- {label} {verb} expensive top-end; access by turn {target_turn}: {odds}")
        printed = True

    layered_t3 = report.get("layered_chances", {}).get(3, {})
    if layered_t3.get("creatures"):
        c = layered_t3["creatures"]
        print(f"- Turn 3 land access improves with {c['card_name']}: {format_compact_probabilities(c['play'], c['draw'], play_draw)}")
        printed = True

    for name in sorted(modifier_improvements):
        row = next((r for r in report["modifier_adjusted_chances"] if r["name"] == name), None)
        if not row:
            continue
        if row["chance_color_and_land_access_by_curve_turn_on_play"] >= 100.0 and row["chance_color_and_land_access_by_curve_turn_on_draw"] >= 100.0:
            print(f"- {name} is accessible with active Llanowar Elves")
        else:
            print(f"- {name} improves with active Llanowar Elves but still needs more lands")
        printed = True

    if not printed:
        print("- None")


def print_verbose_report(report: dict):
    print("\n" + "=" * 60)
    print("HAND MATH REPORT")
    print("=" * 60)
    print(f"Lands in hand: {report['hand_lands']}")
    print(f"Lands remaining in deck: {report['deck_lands_remaining']} (out of {report['remaining_deck_size']} cards)")

    print("\nLand Drop Probabilities (Natural Draws):")
    for target, chances in sorted(report["land_drop_chances"].items()):
        suffix = "rd" if target == 3 else "th"
        print(f"- Hit {target}{suffix} land by Turn {target}: Play {chances['play']}% | Draw {chances['draw']}%")

    has_layers = False
    layered = report.get("layered_chances", {})
    for target in [3, 4, 5]:
        t_chances = layered.get(target, {})
        if (t_chances.get("creatures") or t_chances.get("draw") or
            t_chances.get("search") or t_chances.get("filtering")):
            has_layers = True
            break

    if has_layers:
        print("\nLayered Mana Access (Adjusted Probabilities):")
        print("Layers are shown as independent comparisons against natural draws, not as one fully stacked cumulative model.")
        for target in [3, 4, 5]:
            t_chances = layered.get(target, {})
            if (t_chances.get("creatures") or t_chances.get("draw") or
                t_chances.get("search") or t_chances.get("filtering")):
                print(f"* Turn {target} Land Drop:")
                print(f"  - Layer 0 (Natural draws): Play {t_chances['natural']['play']}% | Draw {t_chances['natural']['draw']}%")

                if t_chances.get("creatures"):
                    c = t_chances["creatures"]
                    print(f"  - Layer 1 (With {c['card_name']}): Play {c['play']}% | Draw {c['draw']}%")

                if t_chances.get("draw"):
                    d = t_chances["draw"]
                    print(f"  - Layer 2 (With {d['card_name']}): Play {d['play']}% | Draw {d['draw']}%")

                if t_chances.get("search"):
                    s = t_chances["search"]
                    print(f"  - Layer 3 (With {s['card_name']}): Play {s['play']}% | Draw {s['draw']}%")

                if t_chances.get("filtering"):
                    f_mod = t_chances["filtering"]
                    print(f"  - Layer 4 (With {f_mod['card_name']}): Play {f_mod['play']}% | Draw {f_mod['draw']}%")

    print("\nGeneric Land-Count Access by Curve Turn:")
    print("These probabilities check whether you can reach enough total mana by the target turn. They ignore color requirements and ignore mana modifiers.")
    for spell in report["spell_castability_chances"]:
        status = "(Enough total mana now)" if spell["already_castable"] else f"(Without modifiers: requires {spell['needed_lands']} more natural land{'s' if spell['needed_lands'] != 1 else ''})"
        print(f"- {spell['name']} (MV {spell['mana_value']}): Play {spell['chance_on_play']}% | Draw {spell['chance_on_draw']}% {status}")

    print("\nColor-Aware Card Access by Curve Turn:")
    for spell in report["color_aware_chances"]:
        color_suffix = f" (requires: {spell['required_color']})" if spell['required_color'] else ""
        print(f"- {spell['name']} (MV {spell['mana_value']}){color_suffix}:")
        print(f"  * Land Access: Play {spell['chance_enough_lands_by_curve_turn_on_play']}% | Draw {spell['chance_enough_lands_by_curve_turn_on_draw']}%")
        print(f"  * Color Access: Play {spell['chance_required_color_by_curve_turn_on_play']}% | Draw {spell['chance_required_color_by_curve_turn_on_draw']}%")
        print(f"  * Combined (bottleneck estimate): Play {spell['chance_color_and_land_access_by_curve_turn_on_play']}% | Draw {spell['chance_color_and_land_access_by_curve_turn_on_draw']}%")

    print("\nCard Access Timeline: On Curve / +1 / +2:")
    for card in report["card_access_timelines"]:
        if card["on_curve_play"] < 100.0 or card["on_curve_draw"] < 100.0:
            print(f"- {card['name']} (MV {card['mana_value']}):")
            print(f"  * On Curve (Turn {card['mana_value']}): Play {card['on_curve_play']}% | Draw {card['on_curve_draw']}%")
            print(f"  * +1 Turn (Turn {card['mana_value'] + 1}): Play {card['plus_1_play']}% | Draw {card['plus_1_draw']}%")
            print(f"  * +2 Turns (Turn {card['mana_value'] + 2}): Play {card['plus_2_play']}% | Draw {card['plus_2_draw']}%")

    improved_modifier_cards = find_modifier_improvements(report)
    if improved_modifier_cards:
        print("\nModifier-Adjusted Card Access by Curve Turn:")
        print("Assumes Llanowar Elves survives.")
        print("Currently this section models active Llanowar Elves-style mana creatures. Other modifier types are listed separately and may be modeled in future versions.")
        for spell in report["modifier_adjusted_chances"]:
            color_suffix = f" (requires: {spell['required_color']})" if spell['required_color'] else ""
            print(f"- {spell['name']} (MV {spell['mana_value']}){color_suffix}:")
            if spell["name"] in improved_modifier_cards:
                print("  * With active Llanowar Elves: mana and green-source access are adjusted assuming Elf survives.")
            print(f"  * Land Access: Play {spell['chance_enough_lands_by_curve_turn_on_play']}% | Draw {spell['chance_enough_lands_by_curve_turn_on_draw']}%")
            print(f"  * Color Access: Play {spell['chance_required_color_by_curve_turn_on_play']}% | Draw {spell['chance_required_color_by_curve_turn_on_draw']}%")
            print(f"  * Combined (bottleneck estimate): Play {spell['chance_color_and_land_access_by_curve_turn_on_play']}% | Draw {spell['chance_color_and_land_access_by_curve_turn_on_draw']}%")

    if report.get("critical_hit"):
        print("\nCritical Hit Window:")
        for line in format_critical_hit_lines(report["critical_hit"]):
            print(f"- {line}")

    if report.get("live_draws") and not report.get("critical_hit"):
        live = report["live_draws"]
        print("\nLive Draws by Turn 3:")
        print(f"- {format_live_draw_line(live)}")
        if live.get("draw_quality"):
            print(f"- Draw quality: {live['draw_quality']}")
        if live.get("reasons"):
            for reason, count in sorted(live["reasons"].items()):
                noun = "card" if count == 1 else "cards"
                print(f"- {reason}: {count} {noun}")

    if report["mana_modifiers"]:
        print("\nMana Modifiers in Hand:")
        for mod in report["mana_modifiers"]:
            print(f"- {mod['name']} ({', '.join(mod['categories'])})")


def print_coaching_and_technical_details(result: dict):
    if result.get("coaching_summary"):
        print("\nCoaching Summary:")
        for msg in result["coaching_summary"]:
            print(f"- {msg}")

    print("\nTechnical Details - Reasons:")
    if result["reasons"]:
        for reason in result["reasons"]:
            print(f"- {reason}")
    else:
        print("- None")

    print("\nTechnical Details - Risks:")
    if result["risks"]:
        for risk in result["risks"]:
            print(f"- {risk}")
    else:
        print("- None")
    print("=" * 60)


def print_evaluation_for_hand(deck: list, hand: list, play_draw: str = None, verbose: bool = False):
    print("\nEvaluating hand...")
    print("-" * 40)
    print_selected_hand(hand)
    print("-" * 40)

    result = evaluate_opening_hand(hand, play_draw=play_draw)

    hand_percentile = None
    percentile_error = None
    try:
        hand_percentile = calculate_hand_percentile(deck, hand, num_simulations=1000, seed=42)
    except Exception as e:
        percentile_error = f"Failed to calculate deck-relative percentile: {e}"

    print(f"\nRecommendation: {result['recommendation']}")
    print(f"\nKeep Confidence:\n{result['confidence']}")
    if result.get("baseline_comparison"):
        print(f"\nNext-hand comparison: {result['baseline_comparison']['summary']}")

    if hand_percentile is not None:
        print(f"\nDeck-relative percentile: {hand_percentile}%")
        if hand_percentile <= 25.0:
            quality = "Below average for this deck"
        elif hand_percentile <= 45.0:
            quality = "Slightly below average for this deck"
        elif hand_percentile <= 60.0:
            quality = "Around average for this deck"
        elif hand_percentile <= 75.0:
            quality = "Above average for this deck"
        else:
            quality = "Premium opener for this deck"
        print(f"Hand Quality: {quality}")
    elif percentile_error:
        print(f"\nDeck-relative percentile: {percentile_error}")

    report = build_hand_math_report(deck, hand, result["recommendation"], result["confidence"], play_draw)
    if report:
        if verbose:
            print_verbose_report(report)
        else:
            print_compact_report(report, result, hand, play_draw=play_draw)

    if verbose:
        print_coaching_and_technical_details(result)


def run_saved_hand(deck: list, hand_input: str, verbose: bool = False):
    hand, play_draw = parse_hand_selection(deck, hand_input)
    print_evaluation_for_hand(deck, hand, play_draw=play_draw, verbose=verbose)


def run_demo_hands(deck: list, demo_hands_path: str, verbose: bool = False):
    try:
        with open(demo_hands_path, encoding="utf-8") as demo_file:
            hand_lines = [line.strip() for line in demo_file if line.strip() and not line.strip().startswith("#")]
    except FileNotFoundError as e:
        raise FileNotFoundError(f"Demo hands file not found at: {demo_hands_path}") from e

    for idx, hand_input in enumerate(hand_lines, 1):
        print("\n" + "=" * 60)
        print(f"DEMO HAND {idx}: {hand_input}")
        print("=" * 60)
        run_saved_hand(deck, hand_input, verbose=verbose)

def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Evaluate an MTG Limited opening hand.")
    parser.add_argument("--verbose", action="store_true", help="Print the full detailed hand math report.")
    parser.add_argument("--deck-file", default="data/sample_deck.txt", help="Path to a simple or Arena-export decklist file.")
    parser.add_argument("--hand", help="Run one saved hand non-interactively, e.g. --hand \"p 1, 2, 3, 4, 5, 8, 12\".")
    parser.add_argument("--demo-hands", help="Run multiple saved hands from a text file, one hand per line.")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    display_welcome()

    decklist_path = args.deck_file
    try:
        deck = parse_decklist(decklist_path)
    except FileNotFoundError as e:
        print(f"Error: Could not load decklist. {e}")
        sys.exit(1)
    except UnknownCardMetadataError as e:
        print(f"Error: Could not load decklist. {e}")
        sys.exit(1)

    display_deck(deck, decklist_path)

    try:
        if args.hand:
            run_saved_hand(deck, args.hand, verbose=args.verbose)
            return
        if args.demo_hands:
            run_demo_hands(deck, args.demo_hands, verbose=args.verbose)
            return
    except (ValueError, FileNotFoundError) as e:
        print(f"Error: {e}")
        sys.exit(1)

    hand, play_draw = get_hand_from_user(deck, return_play_draw=True)
    print_evaluation_for_hand(deck, hand, play_draw=play_draw, verbose=args.verbose)

if __name__ == "__main__":
    main()


